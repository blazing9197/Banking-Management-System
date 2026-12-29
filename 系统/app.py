import os
from utils import load_data, save_data
from db import get_db_connection
from flask import  Response
from io import StringIO
from urllib.parse import quote
import csv
from flask import jsonify
import io
from customer_routes import customer_bp
from flask import Flask, render_template, request, redirect, url_for, session
import time, random, re
import pymysql

app = Flask(__name__)
app.secret_key = 'your_secret_key'
app.register_blueprint(customer_bp)

# 加载客户信息
def load_customers_from_db():
    conn = get_db_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT * FROM userInfo")
            customers = cursor.fetchall()
            return customers
    finally:
        conn.close()


# 用于短信验证码的全局状态
current_code = ''
code_time = 0
code_expire = 300  # 秒
wrong_attempts = 0
lockout_until = 0
last_register_code_time = 0
last_login_code_time = 0


# 手机号/身份证校验
PHONE_REGEX = r'^1[3-9]\d{9}$'
PID_REGEX = r'^\d{17}[\dXx]$'

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '200412',
    'database': 'keshe',
    'port': 3306,
    'charset': 'utf8mb4'
}
# 数据目录路径
data_dir = os.path.join(os.path.dirname(__file__), 'data')

# ------------------------ 登录系统 ------------------------

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        if username == 'admin' and password == 'admin123':
            session.pop('_flashes', None)
            session['user'] = username
            session['role'] = 'admin'
            return redirect('/admin/dashboard')
        else:
            return render_template('login.html', error='用户名或密码错误')

    session.pop('_flashes', None)
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/admin/dashboard')
def admin_dashboard():
    if session.get('role') != 'admin':
        return redirect('/login')
    return render_template('admin_home.html')

@app.route('/customer/dashboard')
def customer_dashboard():
    if session.get('role') != 'customer':
        return redirect('/login')
    return render_template('customer_dashboard.html')


# ------------------------ 发送验证码（登录/注册） ------------------------
@app.route('/send_sms_code', methods=['GET'])
def send_sms_code():
    global current_code, code_time, last_register_code_time, last_login_code_time
    global wrong_attempts, lockout_until

    phone = request.args.get('phone', '').strip()
    mode = request.args.get('mode', 'login')  # 默认为登录模式
    pid = request.args.get('pid', '').strip()

    if not re.match(PHONE_REGEX, phone):
        return "手机号格式错误"

    now = time.time()

    if now < lockout_until:
        return f"账号已锁定，请等待 {int((lockout_until - now) // 60) + 1} 分钟后再试"

    # ❗ 这里根据 mode 判断冷却时间
    if mode == 'register':
        if last_register_code_time and now - last_register_code_time < 60:
            return f"注册验证码发送过于频繁，请等待 {60 - int(now - last_register_code_time)} 秒"
    else:
        if last_login_code_time and now - last_login_code_time < 60:
            return f"登录验证码发送过于频繁，请等待 {60 - int(now - last_login_code_time)} 秒"

    try:
        conn = pymysql.connect(**DB_CONFIG, cursorclass=pymysql.cursors.DictCursor)
        cursor = conn.cursor()

        cursor.execute("SELECT customerName FROM userInfo WHERE telephone=%s", (phone,))
        result = cursor.fetchone()
        conn.close()

        if mode == 'login' and not result:
            return "账号不存在，请先注册"

        if mode == 'register':
            if result:
                return "该手机号已注册，请直接登录"
            if not pid or not re.match(PID_REGEX, pid):
                return "请填写正确的身份证号"

        # ✅ 生成验证码
        current_code = str(random.randint(100000, 999999))
        code_time = now
        wrong_attempts = 0

        # ✅ 分别记录冷却时间
        if mode == 'register':
            last_register_code_time = now
        else:
            last_login_code_time = now

        session['sms_code'] = current_code
        session['sms_code_phone'] = phone
        session['sms_code_time'] = now

        return f"验证码已发送：{current_code}（5分钟内有效）"

    except Exception as e:
        return f"数据库错误：{str(e)}"


# ------------------------ 短信验证码登录 ------------------------

# 手机号+验证码登录客户
@app.route('/login_sms', methods=['GET', 'POST'])
def login_sms():
    if request.method == 'GET':
        # 访问登录页面，返回 html
        return render_template('login_sms.html')

    # 处理登录请求（POST）
    global wrong_attempts, lockout_until, current_code, code_time

    phone = request.form.get('phone', '').strip()
    code = request.form.get('code', '').strip()

    if not phone or not code:
        return jsonify({'status': 'error', 'message': '请输入手机号和验证码'})

    if not re.match(PHONE_REGEX, phone):
        return jsonify({'status': 'error', 'message': '手机号格式错误'})

    now = time.time()

    if now < lockout_until:
        return jsonify({'status': 'error', 'message': '账号已锁定，请5分钟后再试'})

    if now - code_time > code_expire:
        return jsonify({'status': 'error', 'message': '验证码已过期'})

    if code != current_code:
        wrong_attempts += 1
        if wrong_attempts >= 5:
            lockout_until = now + 300
            return jsonify({'status': 'error', 'message': '错误次数过多，账号已锁定'})
        else:
            return jsonify({'status': 'error', 'message': f'验证码错误（剩余尝试：{5 - wrong_attempts}次）'})

    try:
        conn = pymysql.connect(**DB_CONFIG, cursorclass=pymysql.cursors.DictCursor)
        cursor = conn.cursor()
        cursor.execute("SELECT customerID, customerName FROM userInfo WHERE telephone=%s", (phone,))
        result = cursor.fetchone()
        conn.close()

        if not result:
            return jsonify({'status': 'error', 'message': '账号不存在'})

        session['user'] = result['customerID']  # result 是字典，可以直接用字符串键
        session['role'] = 'customer'
        session['customer_name'] = result['customerName']
        return jsonify({'status': 'success', 'message': f'欢迎回来，{result["customerName"]}！',
                        'redirect_url': url_for('customer.customer_home')})

    except Exception as e:
        return jsonify({'status': 'error', 'message': f'登录失败：{str(e)}'})



# ------------------------ 短信验证码注册 ------------------------

@app.route('/register_sms', methods=['GET', 'POST'])
def register_sms():
    if request.method == 'GET':
        return render_template('register_sms.html')

    try:
        print("收到注册请求，表单数据:", request.form)

        name = request.form.get('name', '').strip()
        pid = request.form.get('pid', '').strip().upper()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        code = request.form.get('code', '').strip()

        if not all([name, pid, phone, code]):
            return jsonify({'status': 'error', 'message': '请填写完整信息'})

        if not re.match(PHONE_REGEX, phone):
            return jsonify({'status': 'error', 'message': '手机号格式不正确'})
        if not re.match(PID_REGEX, pid):
            return jsonify({'status': 'error', 'message': '身份证格式不正确'})

        if 'sms_code' not in session or 'sms_code_phone' not in session or 'sms_code_time' not in session:
            return jsonify({'status': 'error', 'message': '请先获取验证码'})

        if session['sms_code_phone'] != phone:
            return jsonify({'status': 'error', 'message': '手机号与验证码不匹配'})

        if time.time() - session['sms_code_time'] > code_expire:
            return jsonify({'status': 'error', 'message': '验证码已过期'})

        if code != session['sms_code']:
            return jsonify({'status': 'error', 'message': '验证码错误'})

        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM userInfo WHERE telephone=%s OR PID=%s", (phone, pid))
        if cursor.fetchone():
            conn.close()
            return jsonify({'status': 'error', 'message': '手机号或身份证已被注册'})

        cursor.execute(
            "INSERT INTO userInfo (customerName, PID, telephone, address) VALUES (%s, %s, %s, %s)",
            (name, pid, phone, address or None)
        )
        conn.commit()
        conn.close()

        return jsonify({'status': 'success', 'message': '注册成功，请登录'})

    except Exception as e:
        print("注册异常:", str(e))
        return jsonify({'status': 'error', 'message': f'注册失败：{str(e)}'})

# ------------------------ 首页 ------------------------
@app.route('/')
def index():
    # 如果已登录，根据角色跳转到对应页面
    if 'role' in session:
        if session['role'] == 'admin':
            return redirect(url_for('admin_dashboard'))  # 管理员主页
        elif session['role'] == 'customer':
            return redirect(url_for('customer.customer_home')) # 客户主页（customerID 存在 session['user'] 中）
    return redirect(url_for('login'))  # 未登录用户跳转到登录页

# ------------------------ 客户管理 ------------------------
@app.route('/customers')
def customers():
    # 从数据库中加载客户列表（应读取 userInfo 表）
    customers = load_customers_from_db()  # 返回列表，每项为 {customerID, customerName, PID, telephone, address}

    # 原始模糊搜索（跨多个字段）
    query = request.args.get('q', '').strip()

    # 高级查询参数（字段+模式+值）
    mode = request.args.get('mode', '').strip()     # 查询模式（exact, fuzzy, range）
    field = request.args.get('field', '').strip()   # 要查询的字段（如 telephone）
    value = request.args.get('value', '').strip()   # 精确/模糊的值
    low = request.args.get('low', '').strip()       # 范围查询：下限
    high = request.args.get('high', '').strip()     # 范围查询：上限

    # ---------------- 高级查询 ----------------
    if field and mode:
        if mode == 'exact':
            customers = [c for c in customers if str(c.get(field, '')) == value]

        elif mode == 'fuzzy':
            if field in ['customerName', 'telephone', 'address', 'PID', 'customerID']:
                customers = [c for c in customers if value in str(c.get(field, ''))]

        elif mode == 'range':
            if field == 'customerID':
                try:
                    low_int = int(low)
                    high_int = int(high)
                    customers = [
                        c for c in customers
                        if low_int <= int(str(c.get(field, '0'))) <= high_int
                    ]
                except ValueError:
                    customers = []  # 范围值无效就返回空
            else:
                customers = [
                    c for c in customers
                    if low <= str(c.get(field, '')) <= high
                ]

    # ---------------- 模糊搜索（兼容旧版查询） ----------------
    elif query:
        customers = [
            c for c in customers
            if query in c.get('customerID', '')         # ✅ 客户编号
            or query in c.get('customerName', '')       # ✅ 姓名
            or query in c.get('PID', '')                # ✅ 身份证
            or query in c.get('telephone', '')          # ✅ 电话
            or query in c.get('address', '')            # ✅ 地址
        ]

    # 返回模板，展示客户列表和查询参数
    return render_template(
        'admin_select_customers.html',
        customers=customers,
        query=query,
        mode=mode,
        field=field,
        value=value,
        low=low,
        high=high
    )


@app.route('/customers/add', methods=['GET', 'POST'])
def add_customer():
    next_page = request.args.get('next') or url_for('customers')  # 默认跳回客户列表页

    if request.method == 'POST':
        customerName = request.form['customerName'].strip()
        PID = request.form['PID'].strip().upper()
        telephone = request.form['telephone'].strip()
        address = request.form.get('address', '').strip()

        # ✅ 基础校验
        if not customerName:
            return jsonify({'success': False, 'message': '客户姓名不能为空！'})

        if not re.fullmatch(r'\d{17}[\dXx]', PID):
            return jsonify({'success': False, 'message': '身份证号必须是18位，末位可以是X/x！'})

        if not re.fullmatch(r'\d{11}', telephone):
            return jsonify({'success': False, 'message': '电话号码必须为11位数字！'})

        if not address:
            address = None  # 让数据库存NULL

        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                # 身份证号是否已存在
                cursor.execute("SELECT COUNT(*) AS count FROM userInfo WHERE PID = %s", (PID,))
                pid_exists = cursor.fetchone()['count']
                if pid_exists > 0:
                    return jsonify({'success': False, 'message': '该身份证号已存在，请勿重复添加！'})

                # 电话是否已存在
                cursor.execute("SELECT COUNT(*) AS count FROM userInfo WHERE telephone = %s", (telephone,))
                tel_exists = cursor.fetchone()['count']
                if tel_exists > 0:
                    return jsonify({'success': False, 'message': '该电话号码已存在，请勿重复添加！'})

                # 插入数据
                cursor.execute("""
                    INSERT INTO userInfo (customerName, PID, telephone, address)
                    VALUES (%s, %s, %s, %s)
                """, (customerName, PID, telephone, address))

                new_customer_id = cursor.lastrowid  # 获取新客户ID
                new_card_id = '10103576' + str(new_customer_id).zfill(8)  # 生成卡号

            conn.commit()

            # 返回卡号等信息，前端自行判断是否显示
            return jsonify({
                'success': True,
                'next': next_page,
                'cardID': new_card_id,
                'balance': '1.00',
                'pass': '888888',
                'savingID': '1'
            })
        except Exception as e:
            conn.rollback()
            return jsonify({'success': False, 'message': f'添加失败：{str(e)}'})
        finally:
            conn.close()

    # GET请求
    return render_template('admin_add_customer.html', customer=None)

@app.route('/customers/edit/<id>', methods=['GET', 'POST'])
def edit_customer(id):
    conn = get_db_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT * FROM userInfo WHERE customerID = %s", (id,))
            customer = cursor.fetchone()
            if not customer:
                return jsonify(success=False, message="客户不存在"), 404

            if request.method == 'POST':
                customerName = request.form['customerName'].strip()
                PID = request.form['PID'].strip().upper()
                telephone = request.form['telephone'].strip()
                address = request.form.get('address', '').strip()

                # 空字符串转换为 None，用于写入数据库 NULL
                if address == '' or address.lower() == 'null':
                    address = None

                # 校验身份证号格式
                if not re.match(r'^\d{17}(\d|X|x)$', PID):
                    return jsonify(success=False, message="身份证号格式不正确，必须是18位数字或17位数字加x/X")

                # 校验电话号码格式
                if not re.match(r'^1[3-9]\d{9}$', telephone):
                    return jsonify(success=False, message="电话号码格式不正确，必须是11位数字，且以13-19开头")

                # 判断是否没改任何字段
                def norm(val):  # 归一化空值为字符串 'Null'
                    return 'Null' if val in (None, '') else val.strip()

                if (customerName == customer['customerName']
                    and PID == customer['PID']
                    and telephone == customer['telephone']
                    and norm(address) == norm(customer['address'])):
                    return jsonify(success=False, message="未检测到任何修改~")

                # 检查身份证号重复（排除当前客户）
                cursor.execute("SELECT 1 FROM userInfo WHERE PID = %s AND customerID != %s", (PID, id))
                if cursor.fetchone():
                    return jsonify(success=False, message="身份证号已存在，请重新输入！")

                # 检查电话号码重复（排除当前客户）
                cursor.execute("SELECT 1 FROM userInfo WHERE telephone = %s AND customerID != %s", (telephone, id))
                if cursor.fetchone():
                    return jsonify(success=False, message="联系电话已存在，请重新输入！")

                # 执行更新
                cursor.execute("""
                    UPDATE userInfo
                    SET customerName = %s, PID = %s, telephone = %s, address = %s
                    WHERE customerID = %s
                """, (customerName, PID, telephone, address, id))
                conn.commit()

                return jsonify(success=True)

        return render_template('admin_edit_customer.html', customer=customer)

    except Exception as e:
        conn.rollback()
        return jsonify(success=False, message=f"修改失败：{str(e)}")

    finally:
        conn.close()

@app.route('/customers/delete/<int:id>', methods=['POST'])
def delete_customer(id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM userInfo WHERE customerID = %s", (id,))
        conn.commit()
        return jsonify(success=True)
    except Exception as e:
        conn.rollback()
        # 判断是否外键失败
        msg = "该客户有关联银行卡，无法删除！请先删除所有关联银行卡。" if "foreign key constraint" in str(e).lower() else f"删除失败：{e}"
        return jsonify(success=False, message=msg)
    finally:
        conn.close()


@app.route('/customers/export')
def export_customers():
    print("📦 正在执行导出逻辑")

    customers = load_customers_from_db()  # 你自己的函数

    # 获取查询参数
    mode = request.args.get('mode', '').strip()
    field = request.args.get('field', '').strip()
    value = request.args.get('value', '').strip()
    low = request.args.get('low', '').strip()
    high = request.args.get('high', '').strip()
    query = request.args.get('q', '').strip()

    # ✅ 优先处理高级查询
    if field and mode:
        if mode == 'exact':
            customers = [c for c in customers if str(c.get(field, '')) == value]
        elif mode == 'fuzzy':
            customers = [c for c in customers if value in str(c.get(field, ''))]
        elif mode == 'range':
            try:
                low_val = int(low)
                high_val = int(high)
                customers = [
                    c for c in customers
                    if low_val <= int(c.get(field, 0)) <= high_val
                ]
            except ValueError:
                pass

    # ✅ 模糊搜索（q）
    elif query:
        customers = [
            c for c in customers
            if query in str(c.get('customerID', '')) or
               query in str(c.get('customerName', '')) or
               query in str(c.get('PID', '')) or
               query in str(c.get('telephone', '')) or
               query in str(c.get('address', ''))
        ]

    # 写入 CSV
    output = StringIO()
    output.write('\ufeff')
    writer = csv.DictWriter(output, fieldnames=['customerID', 'customerName', 'PID', 'telephone', 'address'])
    writer.writeheader()
    writer.writerows(customers)
    output.seek(0)

    filename = "筛选顾客信息.csv"
    encoded_filename = quote(filename)

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"
        }
    )

# ------------------------ 银行卡管理 ------------------------
@app.route('/cards')
def cards():
    mode = request.args.get('mode', '').strip()
    field = request.args.get('field', '').strip()
    value = request.args.get('value', '').strip()
    low = request.args.get('low', '').strip()
    high = request.args.get('high', '').strip()
    error = None
    cards = []

    # 允许查询的字段
    valid_fields = ['cardID', 'curID', 'openDate', 'openMoney', 'balance', 'pass', 'IsReportLoss', 'customerID', 'savingID']

    # 允许范围查询的字段
    range_support_fields = ['cardID', 'openDate', 'openMoney', 'balance', 'customerID', 'savingID']

    if field and field not in valid_fields:
        return "查询字段不合法"

    try:
        conn = get_db_connection()
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            base_sql = "SELECT * FROM cardInfo"
            where_clause = ""
            params = []

            # 查询逻辑根据字段和模式控制权限
            if mode and field:
                if field == 'pass':
                    error = "❌ 取款密码字段不支持任何查询模式"
                elif field == 'IsReportLoss' and mode != 'exact' and mode != 'fuzzy':
                    error = "❌ 是否挂失字段仅支持精确查询和模糊查询"
                elif mode == 'range' and field in range_support_fields:
                    # 范围查询
                    where_clause = f"WHERE {field} BETWEEN %s AND %s"
                    params = [low, high]
                elif mode == 'exact':
                    where_clause = f"WHERE {field} = %s"
                    params = [value]
                elif mode == 'fuzzy':
                    where_clause = f"WHERE {field} LIKE %s"
                    params = [f"%{value}%"]
                else:
                    error = "❌ 当前字段不支持该查询模式"

            final_sql = f"{base_sql} {where_clause}"
            cursor.execute(final_sql, params)
            cards = cursor.fetchall()

    except Exception as e:
        error = f"查询失败：{str(e)}"
    finally:
        conn.close()

    return render_template(
        'admin_select_cards.html',
        cards=cards,
        mode=mode,
        field=field,
        value=value,
        low=low,
        high=high,
        error=error
    )


@app.route('/cards/add', methods=['GET', 'POST'])
def add_card():
    conn = get_db_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            if request.method == 'POST':
                cardID = request.form['cardID'].strip()
                savingID = request.form['savingID']
                password = request.form['pass'].strip()
                is_lost = '是' if request.form.get('IsReportLoss') == 'on' else '否'
                customerID = request.form['customerID']

                # 校验：卡号格式必须是16位数字，且以10103576开头
                if not re.fullmatch(r'^10103576\d{8}$', cardID):
                    return jsonify({'success': False, 'message': '卡号必须为16位数字，且以10103576开头！'})

                # 卡号重复校验
                cursor.execute("SELECT 1 FROM cardInfo WHERE cardID = %s", (cardID,))
                if cursor.fetchone():
                    return jsonify({'success': False, 'message': '卡号已存在，请更换！'})

                # 密码校验
                if not re.fullmatch(r'^\d{6}$', password):
                    return jsonify({'success': False, 'message': '密码必须为6位数字！'})

                # 存款类型有效性检查
                cursor.execute("SELECT 1 FROM deposit WHERE savingID = %s", (savingID,))
                if not cursor.fetchone():
                    return jsonify({'success': False, 'message': '存款类型不存在，请重新选择！'})

                # 金额写死为 >=1，开户金额 = 当前余额
                openMoney = balance = 1.00

                # 插入数据
                cursor.execute("""
                    INSERT INTO cardInfo (cardID, openMoney, balance, pass, IsReportLoss, customerID, savingID)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (cardID, openMoney, balance, password, is_lost, customerID, savingID))
                conn.commit()
                return jsonify({'success': True})

            # GET 请求时加载页面
            cursor.execute("SELECT customerID, customerName FROM userInfo")
            customers = cursor.fetchall()

            cursor.execute("SELECT savingID, savingName FROM deposit")
            deposit_types = cursor.fetchall()

            return render_template('admin_add_card.html', customers=customers, deposit_types=deposit_types)
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'message': f'数据库错误：{str(e)}'})
    finally:
        conn.close()


@app.route('/cards/edit/<card_id>', methods=['GET', 'POST'])
def edit_card(card_id):
    conn = get_db_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            # 查询当前卡信息
            cursor.execute("SELECT * FROM cardInfo WHERE cardID = %s", (card_id,))
            card = cursor.fetchone()
            if not card:
                return jsonify(success=False, message="卡片不存在"), 404

            if request.method == 'POST':
                # 接收参数，没传用数据库的原值（避免类型或空值问题）
                curID = request.form.get('curID', card['curID']).strip()
                # 余额可能是空或非法，转换时加判断
                try:
                    balance = float(request.form.get('balance', card['balance']))
                except Exception:
                    return jsonify(success=False, message="账户余额格式不正确")
                password = request.form.get('pass', card['pass']).strip()
                is_lost = '是' if request.form.get('IsReportLoss') == 'on' else '否'
                customerID = request.form.get('customerID', card['customerID'])

                # 开卡日期和开卡金额不允许修改，直接用数据库值
                openDate = card['openDate']
                openMoney = float(card['openMoney'])

                # 密码只能改成888888或者保持不变
                if password != '888888' and password != card['pass']:
                    return jsonify(success=False, message="密码只能修改为初始密码888888")

                # 判断是否有修改，浮点比较允许小误差
                if (curID == card['curID'] and
                        abs(float(balance) - float(card['balance'])) < 1e-6 and
                        password == card['pass'] and
                        is_lost == card['IsReportLoss'] and
                        str(customerID) == str(card['customerID'])):
                    return jsonify(success=False, message="未做任何修改~")

                # 执行更新
                cursor.execute("""
                    UPDATE cardInfo
                    SET curID=%s,
                        openDate=%s,
                        openMoney=%s,
                        balance=%s,
                        pass=%s,
                        IsReportLoss=%s,
                        customerID=%s
                    WHERE cardID=%s
                """, (curID, openDate, openMoney, balance, password, is_lost, customerID, card_id))
                conn.commit()
                return jsonify(success=True)

            # GET请求，返回编辑页面，带客户列表供选择
            cursor.execute("SELECT customerID, customerName FROM userInfo")
            customers = cursor.fetchall()
            return render_template('admin_edit_card.html', card=card, customers=customers)

    except Exception as e:
        conn.rollback()
        return jsonify(success=False, message=f"修改失败：{str(e)}")
    finally:
        conn.close()



@app.route('/cards/delete/<card_id>', methods=['POST'])
def delete_card(card_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM cardInfo WHERE cardID = %s", (card_id,))
        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        conn.rollback()
        # 👉 中文错误提示（判断外键失败）
        if "foreign key constraint fails" in str(e):
            msg = "该银行卡有关联的交易记录，无法删除！请先删除相关交易记录。"
        else:
            msg = f"删除失败：{str(e)}"
        return jsonify({'success': False, 'message': msg})
    finally:
        conn.close()


@app.route('/cards/export')
def export_cards():
    print("📦 正在执行银行卡导出逻辑")

    # 获取查询参数
    mode = request.args.get('mode', '').strip()
    field = request.args.get('field', '').strip()
    value = request.args.get('value', '').strip()
    low = request.args.get('low', '').strip()
    high = request.args.get('high', '').strip()
    query = request.args.get('q', '').strip()

    # 连接数据库
    conn = pymysql.connect(**DB_CONFIG, cursorclass=pymysql.cursors.DictCursor)
    try:
        sql = "SELECT cardID, curID, openDate, openMoney, balance, pass, IsReportLoss, customerID, savingID FROM cardInfo WHERE 1=1"
        params = []

        if field and mode:
            if mode == 'exact':
                sql += f" AND {field} = %s"
                params.append(value)
            elif mode == 'fuzzy':
                sql += f" AND {field} LIKE %s"
                params.append(f"%{value}%")
            elif mode == 'range':
                try:
                    low_val = float(low)
                    high_val = float(high)
                    sql += f" AND {field} BETWEEN %s AND %s"
                    params.extend([low_val, high_val])
                except ValueError:
                    pass
        elif query:
            sql += " AND (cardID LIKE %s OR curID LIKE %s OR customerID LIKE %s OR savingID LIKE %s)"
            like_query = f"%{query}%"
            params.extend([like_query] * 4)

        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            cards = cursor.fetchall()
    finally:
        conn.close()

    # ✅ 筛选处理逻辑
    if field and mode:
        if mode == 'exact':
            cards = [c for c in cards if str(c.get(field, '')) == value]
        elif mode == 'fuzzy':
            cards = [c for c in cards if value in str(c.get(field, ''))]
        elif mode == 'range':
            try:
                low_val = float(low)
                high_val = float(high)
                cards = [c for c in cards if low_val <= float(c.get(field, 0)) <= high_val]
            except ValueError:
                pass
    elif query:
        cards = [
            c for c in cards
            if query in str(c.get('cardID', '')) or
               query in str(c.get('curID', '')) or
               query in str(c.get('customerID', '')) or
               query in str(c.get('savingID', ''))
        ]

    # ✅ 写入 CSV
    output = StringIO()
    output.write('\ufeff')
    writer = csv.DictWriter(output, fieldnames=[
        'cardID', 'curID', 'openDate', 'openMoney',
        'balance', 'pass', 'IsReportLoss', 'customerID', 'savingID'
    ])
    writer.writeheader()
    writer.writerows(cards)
    output.seek(0)

    filename = "银行卡信息.csv"
    encoded_filename = quote(filename)

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"}
    )

@app.route('/cards/reset_pass/<card_id>', methods=['GET', 'POST'])
def reset_card_password(card_id):
    if session.get('role') != 'admin':
        return redirect('/login')

    conn = get_db_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT * FROM cardInfo WHERE cardID = %s", (card_id,))
            card = cursor.fetchone()
            if not card:
                return '卡片不存在', 404

            message = ''
            if request.method == 'POST':
                new_password = request.form['new_password']
                confirm_password = request.form['confirm_password']
                if new_password != confirm_password:
                    message = '两次密码输入不一致'
                else:
                    # 可以选择加密或不加密（以下为不加密存储）
                    cursor.execute("UPDATE cardInfo SET pass = %s WHERE cardID = %s", (new_password, card_id))
                    conn.commit()
                    message = '密码已成功重置！'

            return render_template('customer_reset_card_password.html', card=card, message=message)
    except Exception as e:
        conn.rollback()
        return f"重置密码失败：{e}"
    finally:
        conn.close()

# ------------------------ 存款业务管理 ------------------------
@app.route('/deposits')
def deposits():
    conn = get_db_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            query_sql = """
                SELECT 
                    deposit.savingID, deposit.savingName, deposit.descrip
                FROM deposit
            """
            filters = []
            params = []

            field_map = {
                'savingID': 'deposit',
                'savingName': 'deposit',
                'descrip': 'deposit',
            }

            mode = request.args.get('mode', '').strip()
            field = request.args.get('field', '').strip()
            value = request.args.get('value', '').strip()
            low = request.args.get('low', '').strip()
            high = request.args.get('high', '').strip()
            error = None

            if field and field not in field_map:
                return "无效字段"

            if field and mode:
                qualified_field = f"{field_map[field]}.{field}"
                if mode == 'exact':
                    filters.append(f"{qualified_field} = %s")
                    params.append(value)
                elif mode == 'fuzzy':
                    filters.append(f"{qualified_field} LIKE %s")
                    params.append(f"%{value}%")
                elif mode == 'range':
                    filters.append(f"{qualified_field} BETWEEN %s AND %s")
                    params.extend([low, high])

            if filters:
                query_sql += " WHERE " + " AND ".join(filters)

            cursor.execute(query_sql, tuple(params))
            deposits = cursor.fetchall()

            return render_template(
                'admin_select_deposits.html',
                deposits=deposits,
                mode=mode,
                field=field,
                value=value,
                low=low,
                high=high,
                error=error
            )
    except Exception as e:
        return f"查询失败：{e}"
    finally:
        conn.close()

@app.route('/deposits/add', methods=['GET', 'POST'])
def add_deposit():
    next_url = request.args.get('next') or url_for('cards')
    from_card = request.args.get('from_card') == '1'

    conn = get_db_connection()
    try:
        if request.method == 'POST':
            savingName = request.form.get('savingName', '').strip()
            year_str = request.form.get('year', '').strip()
            descrip = request.form.get('descrip', '').strip()

            if not savingName:
                return jsonify({"success": False, "message": "存款名称不能为空！"})

            # 如果是“定期”或“零存整取”，需要年份
            if savingName in ['定期', '零存整取']:
                if not year_str.isdigit():
                    return jsonify({"success": False, "message": "❌ 年份格式错误，请填写数字！"})
                year_num = int(year_str)
                if year_num < 1 or year_num > 99:
                    return jsonify({"success": False, "message": "❌ 年份必须在1到99之间！"})

                def number_to_chinese(num):
                    digits = ['零','一','二','三','四','五','六','七','八','九']
                    if num < 10:
                        return digits[num]
                    elif num < 20:
                        return '十' + (digits[num % 10] if num % 10 != 0 else '')
                    else:
                        return digits[num // 10] + '十' + (digits[num % 10] if num % 10 != 0 else '')

                chinese_year = number_to_chinese(year_num)
                full_name = f"{savingName}{chinese_year}年"
            else:
                full_name = savingName

            with conn.cursor() as cursor:
                # 判重
                cursor.execute(
                    "SELECT COUNT(*) as count FROM deposit WHERE savingName=%s",
                    (full_name,)
                )
                res = cursor.fetchone()
                if res['count'] > 0:
                    return jsonify({"success": False, "message": f"业务【{full_name}】已存在，不能重复添加！"})

                # 插入
                cursor.execute(
                    "INSERT INTO deposit (savingName, descrip) VALUES (%s, %s)",
                    (full_name, descrip or None)
                )
            conn.commit()

            # ✅ 添加成功后，如果是从添加银行卡跳过来的，就带上跳转参数
            if from_card:
                return jsonify({
                    "success": True,
                    "redirect": f"{next_url}?from_card=1"
                })

            return jsonify({"success": True})

        return render_template('admin_add_deposit.html')

    except pymysql.err.IntegrityError:
        conn.rollback()
        return jsonify({"success": False, "message": "数据库唯一约束冲突，添加失败！"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"添加失败：{str(e)}"})
    finally:
        conn.close()


@app.route('/deposits/edit/<savingID>', methods=['GET', 'POST'])
def edit_deposit(savingID):
    conn = get_db_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT * FROM deposit WHERE savingID = %s", (savingID,))
            deposit = cursor.fetchone()
            if not deposit:
                return "业务不存在", 404

            if request.method == 'POST':
                savingName = request.form['savingName'].strip()
                descrip = request.form['descrip'].strip()

                # 判断是否修改了内容
                if savingName == deposit['savingName'] and descrip == deposit['descrip']:
                    return jsonify({"success": False, "message": "未做任何修改"})

                cursor.execute("""
                    UPDATE deposit
                    SET savingName = %s, descrip = %s
                    WHERE savingID = %s
                """, (savingName, descrip, savingID))
                conn.commit()
                return jsonify({"success": True})

        return render_template('admin_edit_deposit.html', deposit=deposit)
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": f"修改失败：{e}"})
    finally:
        conn.close()


@app.route('/deposits/delete/<savingID>')
def delete_deposit(savingID):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM deposit WHERE savingID = %s", (savingID,))
        conn.commit()
        return redirect(url_for('deposits'))
    except Exception as e:
        conn.rollback()
        return f"删除失败：{e}"
    finally:
        conn.close()


@app.route('/deposits/export')
def export_deposits():
    mode = request.args.get('mode', '').strip()
    field = request.args.get('field', '').strip()
    value = request.args.get('value', '').strip()
    low = request.args.get('low', '').strip()
    high = request.args.get('high', '').strip()
    query = request.args.get('q', '').strip()

    conn = get_db_connection()
    try:
        sql = "SELECT savingID, savingName, descrip FROM deposit WHERE 1=1"
        params = []

        if field and mode:
            if mode == 'exact':
                sql += f" AND {field} = %s"
                params.append(value)
            elif mode == 'fuzzy':
                sql += f" AND {field} LIKE %s"
                params.append(f"%{value}%")
            elif mode == 'range':
                try:
                    low_val = float(low)
                    high_val = float(high)
                    sql += f" AND {field} BETWEEN %s AND %s"
                    params.extend([low_val, high_val])
                except ValueError:
                    pass
        elif query:
            sql += " AND (savingID LIKE %s OR savingName LIKE %s OR descrip LIKE %s)"
            like_query = f"%{query}%"
            params.extend([like_query]*3)

        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(sql, params)
            deposits = cursor.fetchall()

        # 这里用你现有的导出函数写成内存流导出，或者导出到文件后返回下载，这里示例用内存流导出：
        import csv
        from io import StringIO
        from flask import Response
        from urllib.parse import quote

        output = StringIO()
        output.write('\ufeff')  # 防止Excel乱码
        writer = csv.DictWriter(output, fieldnames=['savingID', 'savingName', 'descrip'])
        writer.writeheader()
        writer.writerows(deposits)
        output.seek(0)

        filename = "存款业务信息.csv"
        encoded_filename = quote(filename)
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"}
        )
    finally:
        conn.close()


# ------------------------ 交易管理 -----------------------
@app.route('/transactions')
def transactions():
    conn = get_db_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT * FROM tradeInfo ORDER BY tradeDate DESC")
            transactions = cursor.fetchall()
        return render_template('admin_select_trade.html', transactions=transactions)
    except Exception as e:
        return f"加载交易记录失败：{e}"
    finally:
        conn.close()

@app.route('/transactions/delete/<int:transactionID>')
def delete_transaction(transactionID):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM tradeInfo WHERE tradeID = %s", (transactionID,))
        conn.commit()
        return redirect(url_for('transactions'))
    except Exception as e:
        conn.rollback()
        return f"<script>alert('❌ 删除失败：{e}'); window.location.href='/transactions';</script>"
    finally:
        conn.close()

@app.route('/transactions/export')
def export_transactions():
    conn = get_db_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("""
                SELECT tradeID, cardID, tradeDate, tradeType, tradeMoney, remark 
                FROM tradeInfo 
                ORDER BY tradeDate DESC
            """)
            transactions = cursor.fetchall()

        # 创建内存中的CSV内容
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(['交易编号', '卡号', '交易日期', '交易类型', '交易金额', '备注'])
        for row in transactions:
            writer.writerow([
                row['tradeID'],
                row['cardID'],
                row['tradeDate'],
                row['tradeType'],
                row['tradeMoney'],
                row['remark'] or ''
            ])

        response = Response(output.getvalue(), content_type='text/csv; charset=utf-8-sig')
        response.headers['Content-Disposition'] = 'attachment; filename=transactions_export.csv'
        return response
    except Exception as e:
        return f"导出失败：{e}"
    finally:
        conn.close()

@app.route('/transactions/export_summary')
def export_transaction_summary():
    conn = get_db_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            # 按卡号统计交易总额（只统计交易金额，交易类型不限）
            cursor.execute("""
                SELECT cardID, SUM(tradeMoney) AS totalAmount
                FROM tradeInfo
                GROUP BY cardID
                ORDER BY totalAmount DESC
            """)
            data = cursor.fetchall()

        # 创建内存中的csv文件
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['卡号', '交易总额'])
        for row in data:
            writer.writerow([row['cardID'], float(row['totalAmount'])])
        output.seek(0)

        # 返回文件给浏览器下载
        return Response(
            output,
            mimetype="text/csv",
            headers={"Content-Disposition":"attachment;filename=transaction_summary.csv"}
        )
    finally:
        conn.close()


@app.route('/transactions/export_monthly_summary')
def export_monthly_summary():
    conn = get_db_connection()
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            # 按年月统计交易额总和
            cursor.execute("""
                SELECT DATE_FORMAT(tradeDate, '%Y-%m') AS month, SUM(tradeMoney) AS totalAmount
                FROM tradeInfo
                GROUP BY month
                ORDER BY month DESC
            """)
            data = cursor.fetchall()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['月份', '交易总额'])
        for row in data:
            writer.writerow([row['month'], float(row['totalAmount'])])
        output.seek(0)

        return Response(
            output,
            mimetype="text/csv",
            headers={"Content-Disposition":"attachment;filename=monthly_transaction_summary.csv"}
        )
    finally:
        conn.close()

@app.route('/transactions/delete/<int:index>')
def delete_transaction_pic(index):
    tradeInfo = load_data(os.path.join(data_dir, 'transactions.json'))
    if 0 <= index < len(tradeInfo):
        tradeInfo.pop(index)
        save_data(os.path.join(data_dir, 'transactions.json'), tradeInfo)
    return redirect(url_for('transactions'))


# ✅ 合并折线图 + 柱状图为一个图表模块页面
@app.route('/admin/statistics')
def admin_statistics():
    import pymysql
    conn = pymysql.connect(**DB_CONFIG, cursorclass=pymysql.cursors.DictCursor)
    cursor = conn.cursor()

    # 1. 交易类型占比（存入、支取、转账单独统计）
    cursor.execute("""
        SELECT
            tradeType AS tradeTypeCategory,
            SUM(tradeMoney) AS total
        FROM tradeInfo
        WHERE tradeType IN ('存入', '支取')
        GROUP BY tradeType;
    """)
    type_result = cursor.fetchall()
    type_labels = [row['tradeTypeCategory'] for row in type_result]
    type_values = [float(row['total']) for row in type_result]

    # 2. 按日交易趋势（多折线图）
    cursor.execute("""
        SELECT
            DATE(tradeDate) AS date,
            SUM(CASE WHEN tradeType = '存入' THEN tradeMoney ELSE 0 END) AS deposit_total,
            SUM(CASE WHEN tradeType = '支取' THEN tradeMoney ELSE 0 END) AS withdraw_total,
            SUM(CASE WHEN remark LIKE '%转账%' THEN tradeMoney ELSE 0 END) AS transfer_total
        FROM tradeInfo
        GROUP BY DATE(tradeDate)
        ORDER BY date ASC
    """)
    result = cursor.fetchall()
    date_labels = [row['date'].strftime('%Y-%m-%d') for row in result]
    deposit_series = [float(row['deposit_total']) for row in result]
    withdraw_series = [float(row['withdraw_total']) for row in result]
    transfer_series = [float(row['transfer_total']) for row in result]

    # 3. 客户交易总额（柱状图）
    cursor.execute("""
        SELECT u.customerName, SUM(t.tradeMoney) AS total
        FROM tradeInfo t
        JOIN cardInfo c ON t.cardID = c.cardID
        JOIN userInfo u ON c.customerID = u.customerID
        GROUP BY u.customerName
    """)
    customer_result = cursor.fetchall()
    customer_labels = [row['customerName'] for row in customer_result]
    customer_totals = [float(row['total']) for row in customer_result]

    # 4. 按小时交易趋势（多折线图）
    cursor.execute("""
        SELECT
            DATE_FORMAT(tradeDate, '%Y-%m-%d %H:00:00') AS hour,
            SUM(CASE WHEN tradeType = '存入' THEN tradeMoney ELSE 0 END) AS deposit_total,
            SUM(CASE WHEN tradeType = '支取' THEN tradeMoney ELSE 0 END) AS withdraw_total,
            SUM(CASE WHEN remark LIKE '%转账%' THEN tradeMoney ELSE 0 END) AS transfer_total
        FROM tradeInfo
        GROUP BY hour
        ORDER BY hour ASC
    """)
    hour_result = cursor.fetchall()
    hour_labels = [row['hour'] for row in hour_result]
    hour_deposit_series = [float(row['deposit_total']) for row in hour_result]
    hour_withdraw_series = [float(row['withdraw_total']) for row in hour_result]
    hour_transfer_series = [float(row['transfer_total']) for row in hour_result]

    cursor.close()
    conn.close()

    return render_template('admin_statistics.html',
        type_labels=type_labels,
        type_values=type_values,
        date_labels=date_labels,
        deposit_series=deposit_series,
        withdraw_series=withdraw_series,
        transfer_series=transfer_series,
        customer_labels=customer_labels,
        customer_totals=customer_totals,
        hour_labels=hour_labels,
        hour_deposit_series=hour_deposit_series,
        hour_withdraw_series=hour_withdraw_series,
        hour_transfer_series=hour_transfer_series
    )

# ------------------------ 运行应用 ------------------------
if __name__ == '__main__':
    app.run(debug=True)