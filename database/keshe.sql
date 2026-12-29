/*
 Navicat Premium Data Transfer

 Source Server         : web
 Source Server Type    : MySQL
 Source Server Version : 80021
 Source Host           : localhost:3306
 Source Schema         : keshe

 Target Server Type    : MySQL
 Target Server Version : 80021
 File Encoding         : 65001

 Date: 29/12/2026 23:47:39
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for cardinfo
-- ----------------------------
DROP TABLE IF EXISTS `cardinfo`;
CREATE TABLE `cardinfo`  (
  `cardID` char(16) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `curID` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT 'RMB',
  `openDate` timestamp(0) NULL DEFAULT CURRENT_TIMESTAMP(0),
  `openMoney` decimal(13, 2) NOT NULL,
  `balance` decimal(13, 2) NOT NULL,
  `pass` char(6) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT '888888',
  `IsReportLoss` varchar(2) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT '否',
  `customerID` int(0) NOT NULL,
  `savingID` int(0) NOT NULL,
  PRIMARY KEY (`cardID`) USING BTREE,
  INDEX `customerID`(`customerID`) USING BTREE,
  INDEX `savingID`(`savingID`) USING BTREE,
  CONSTRAINT `cardinfo_ibfk_1` FOREIGN KEY (`customerID`) REFERENCES `userinfo` (`customerID`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `cardinfo_ibfk_2` FOREIGN KEY (`savingID`) REFERENCES `deposit` (`savingID`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of cardinfo
-- ----------------------------
INSERT INTO `cardinfo` VALUES ('1010357600000001', 'RMB', '2025-06-23 14:45:22', 1000.00, 1400.00, '888888', '否', 1, 1);
INSERT INTO `cardinfo` VALUES ('1010357600000002', 'RMB', '2025-06-23 14:45:22', 1.00, 901.00, '888888', '否', 2, 2);
INSERT INTO `cardinfo` VALUES ('1010357600000003', 'RMB', '2025-06-23 14:45:22', 1.00, 101.00, '888888', '否', 3, 2);
INSERT INTO `cardinfo` VALUES ('1010357600000004', 'RMB', '2025-06-23 14:45:22', 1.00, 1.00, '888888', '否', 4, 2);
INSERT INTO `cardinfo` VALUES ('1010357600000005', 'RMB', '2025-06-23 14:45:22', 500.00, 300.00, '888888', '否', 5, 3);
INSERT INTO `cardinfo` VALUES ('1010357600000006', 'RMB', '2025-06-23 14:45:22', 300.00, 300.00, '888888', '否', 6, 3);
INSERT INTO `cardinfo` VALUES ('1010357600000007', 'RMB', '2025-06-23 14:45:22', 200.00, 200.00, '888888', '否', 7, 3);
INSERT INTO `cardinfo` VALUES ('1010357600000008', 'RMB', '2025-06-23 14:45:22', 150.00, 150.00, '888888', '否', 8, 3);
INSERT INTO `cardinfo` VALUES ('1010357600000009', 'RMB', '2025-06-23 14:45:22', 100.00, 100.00, '888888', '否', 9, 3);
INSERT INTO `cardinfo` VALUES ('1010357600000010', 'RMB', '2025-06-23 14:45:22', 80.00, 80.00, '888888', '否', 10, 3);
INSERT INTO `cardinfo` VALUES ('1010357600000011', 'RMB', '2025-06-23 14:54:05', 1.00, 501.00, '888888', '否', 11, 1);
INSERT INTO `cardinfo` VALUES ('1010357600000012', 'RMB', '2025-06-23 14:55:33', 1.00, 10001.00, '123456', '否', 1, 9);
INSERT INTO `cardinfo` VALUES ('1010357600000013', 'RMB', '2026-12-29 23:42:08', 1.00, 1.00, '888888', '否', 13, 1);

-- ----------------------------
-- Table structure for cardinfo_backup
-- ----------------------------
DROP TABLE IF EXISTS `cardinfo_backup`;
CREATE TABLE `cardinfo_backup`  (
  `ID` int(0) NOT NULL AUTO_INCREMENT COMMENT '备份记录ID',
  `backupTime` timestamp(0) NULL DEFAULT CURRENT_TIMESTAMP(0) COMMENT '备份时间',
  `cardID` char(16) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '卡号',
  `balance` decimal(13, 2) NOT NULL COMMENT '余额',
  `openMoney` decimal(13, 2) NOT NULL COMMENT '开户金额',
  `IsReportLoss` varchar(2) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT '否' COMMENT '是否挂失',
  `backupType` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT '转账前' COMMENT '备份类型',
  PRIMARY KEY (`ID`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 27 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of cardinfo_backup
-- ----------------------------
INSERT INTO `cardinfo_backup` VALUES (1, '2025-06-23 14:51:01', '1010357600000001', 1000.00, 1000.00, '否', '触发器备份');
INSERT INTO `cardinfo_backup` VALUES (2, '2025-06-23 14:51:09', '1010357600000001', 2000.00, 1000.00, '否', '触发器备份');
INSERT INTO `cardinfo_backup` VALUES (3, '2025-06-23 14:51:20', '1010357600000001', 1900.00, 1000.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (4, '2025-06-23 14:51:20', '1010357600000002', 1.00, 1.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (6, '2025-06-23 14:51:32', '1010357600000001', 1000.00, 1000.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (7, '2025-06-23 14:51:32', '1010357600000003', 1.00, 1.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (9, '2025-06-23 14:51:56', '1010357600000005', 500.00, 500.00, '否', '触发器备份');
INSERT INTO `cardinfo_backup` VALUES (10, '2025-06-23 14:52:19', '1010357600000005', 1500.00, 500.00, '否', '触发器备份');
INSERT INTO `cardinfo_backup` VALUES (11, '2025-06-23 14:52:34', '1010357600000001', 900.00, 1000.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (12, '2025-06-23 14:52:34', '1010357600000005', 1000.00, 500.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (14, '2025-06-23 14:52:49', '1010357600000005', 500.00, 500.00, '否', '触发器备份');
INSERT INTO `cardinfo_backup` VALUES (15, '2025-06-23 14:54:31', '1010357600000011', 1.00, 1.00, '否', '触发器备份');
INSERT INTO `cardinfo_backup` VALUES (16, '2025-06-23 14:54:38', '1010357600000001', 1400.00, 1000.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (17, '2025-06-23 14:54:38', '1010357600000011', 1001.00, 1.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (19, '2025-06-23 14:55:59', '1010357600000012', 1.00, 1.00, '否', '触发器备份');
INSERT INTO `cardinfo_backup` VALUES (20, '2025-06-23 14:56:08', '1010357600000001', 1900.00, 1000.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (21, '2025-06-23 14:56:08', '1010357600000012', 10001.00, 1.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (23, '2025-06-23 14:58:30', '1010357600000001', 6900.00, 1000.00, '否', '触发器备份');
INSERT INTO `cardinfo_backup` VALUES (24, '2025-06-23 16:19:09', '1010357600000001', 6900.00, 1000.00, '否', '触发器备份');
INSERT INTO `cardinfo_backup` VALUES (25, '2025-06-23 16:19:37', '1010357600000001', 6300.00, 1000.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (26, '2025-06-23 16:19:37', '1010357600000012', 5001.00, 1.00, '否', '转账前');
INSERT INTO `cardinfo_backup` VALUES (27, '2025-11-11 19:08:04', '1010357600000001', 1300.00, 1000.00, '否', '触发器备份');

-- ----------------------------
-- Table structure for deposit
-- ----------------------------
DROP TABLE IF EXISTS `deposit`;
CREATE TABLE `deposit`  (
  `savingID` int(0) NOT NULL AUTO_INCREMENT,
  `savingName` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `descrip` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL,
  PRIMARY KEY (`savingID`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 9 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of deposit
-- ----------------------------
INSERT INTO `deposit` VALUES (1, '活期', '按存款日结算利息');
INSERT INTO `deposit` VALUES (2, '定期一年', '存款期是1年');
INSERT INTO `deposit` VALUES (3, '定期二年', '存款期是2年');
INSERT INTO `deposit` VALUES (4, '定期三年', '存款期是3年');
INSERT INTO `deposit` VALUES (5, '定活两便', NULL);
INSERT INTO `deposit` VALUES (6, '零存整取一年', '存款期是1年');
INSERT INTO `deposit` VALUES (7, '零存整取二年', '存款期是2年');
INSERT INTO `deposit` VALUES (8, '零存整取三年', '存款期是3年');
INSERT INTO `deposit` VALUES (9, '定期四年', '存款期为4年');

-- ----------------------------
-- Table structure for tradeinfo
-- ----------------------------
DROP TABLE IF EXISTS `tradeinfo`;
CREATE TABLE `tradeinfo`  (
  `tradeID` int(0) NOT NULL AUTO_INCREMENT,
  `cardID` char(16) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `tradeDate` datetime(0) NULL DEFAULT CURRENT_TIMESTAMP(0),
  `tradeType` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `tradeMoney` decimal(13, 2) NOT NULL,
  `remark` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL,
  PRIMARY KEY (`tradeID`) USING BTREE,
  INDEX `cardID`(`cardID`) USING BTREE,
  CONSTRAINT `tradeinfo_ibfk_1` FOREIGN KEY (`cardID`) REFERENCES `cardinfo` (`cardID`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 21 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of tradeinfo
-- ----------------------------
INSERT INTO `tradeinfo` VALUES (1, '1010357600000001', '2025-06-23 14:51:01', '存入', 1000.00, '触发器自动记录存入');
INSERT INTO `tradeinfo` VALUES (2, '1010357600000001', '2025-06-23 14:51:09', '支取', 100.00, '触发器自动记录支取');
INSERT INTO `tradeinfo` VALUES (3, '1010357600000001', '2025-06-23 14:51:20', '支取', 900.00, '转账至卡号:1010357600000002');
INSERT INTO `tradeinfo` VALUES (4, '1010357600000002', '2025-06-23 14:51:20', '存入', 900.00, '转账来自卡号:1010357600000001');
INSERT INTO `tradeinfo` VALUES (5, '1010357600000001', '2025-06-23 14:51:32', '支取', 100.00, '转账至卡号:1010357600000003');
INSERT INTO `tradeinfo` VALUES (6, '1010357600000003', '2025-06-23 14:51:32', '存入', 100.00, '转账来自卡号:1010357600000001');
INSERT INTO `tradeinfo` VALUES (7, '1010357600000005', '2025-06-23 14:51:56', '存入', 1000.00, '触发器自动记录存入');
INSERT INTO `tradeinfo` VALUES (8, '1010357600000005', '2025-06-23 14:52:19', '支取', 500.00, '触发器自动记录支取');
INSERT INTO `tradeinfo` VALUES (9, '1010357600000005', '2025-06-23 14:52:34', '支取', 500.00, '转账至卡号:1010357600000001');
INSERT INTO `tradeinfo` VALUES (10, '1010357600000001', '2025-06-23 14:52:34', '存入', 500.00, '转账来自卡号:1010357600000005');
INSERT INTO `tradeinfo` VALUES (11, '1010357600000005', '2025-06-23 14:52:49', '支取', 200.00, '触发器自动记录支取');
INSERT INTO `tradeinfo` VALUES (12, '1010357600000011', '2025-06-23 14:54:31', '存入', 1000.00, '触发器自动记录存入');
INSERT INTO `tradeinfo` VALUES (13, '1010357600000011', '2025-06-23 14:54:38', '支取', 500.00, '转账至卡号:1010357600000001');
INSERT INTO `tradeinfo` VALUES (14, '1010357600000001', '2025-06-23 14:54:38', '存入', 500.00, '转账来自卡号:1010357600000011');
INSERT INTO `tradeinfo` VALUES (15, '1010357600000012', '2025-06-23 14:55:59', '存入', 10000.00, '触发器自动记录存入');
INSERT INTO `tradeinfo` VALUES (16, '1010357600000012', '2025-06-23 14:56:08', '支取', 5000.00, '转账至卡号:1010357600000001');
INSERT INTO `tradeinfo` VALUES (17, '1010357600000001', '2025-06-23 14:56:08', '存入', 5000.00, '转账来自卡号:1010357600000012');
INSERT INTO `tradeinfo` VALUES (18, '1010357600000001', '2025-06-23 16:19:09', '支取', 600.00, '触发器自动记录支取');
INSERT INTO `tradeinfo` VALUES (19, '1010357600000001', '2025-06-23 16:19:37', '支取', 5000.00, '转账至卡号:1010357600000012');
INSERT INTO `tradeinfo` VALUES (20, '1010357600000012', '2025-06-23 16:19:37', '存入', 5000.00, '转账来自卡号:1010357600000001');
INSERT INTO `tradeinfo` VALUES (21, '1010357600000001', '2025-11-11 19:08:04', '存入', 100.00, '触发器自动记录存入');

-- ----------------------------
-- Table structure for userinfo
-- ----------------------------
DROP TABLE IF EXISTS `userinfo`;
CREATE TABLE `userinfo`  (
  `customerID` int(0) NOT NULL AUTO_INCREMENT,
  `customerName` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `PID` char(18) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `telephone` char(11) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `address` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL,
  PRIMARY KEY (`customerID`) USING BTREE,
  UNIQUE INDEX `PID`(`PID`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 13 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of userinfo
-- ----------------------------
INSERT INTO `userinfo` VALUES (1, 'John', '110000000000000001', '13900000001', '江苏省南京市');
INSERT INTO `userinfo` VALUES (2, 'Jane', '110000000000000002', '13900000002', NULL);
INSERT INTO `userinfo` VALUES (3, 'Michael', '110000000000000003', '13900000003', NULL);
INSERT INTO `userinfo` VALUES (4, 'Emily', '110000000000000004', '13900000004', NULL);
INSERT INTO `userinfo` VALUES (5, 'David', '110000000000000005', '13900000005', NULL);
INSERT INTO `userinfo` VALUES (6, 'Sarah', '110000000000000006', '13900000006', NULL);
INSERT INTO `userinfo` VALUES (7, 'Robert', '110000000000000007', '13900000007', NULL);
INSERT INTO `userinfo` VALUES (8, 'Jessica', '110000000000000008', '13900000008', NULL);
INSERT INTO `userinfo` VALUES (9, 'William', '110000000000000009', '13900000009', NULL);
INSERT INTO `userinfo` VALUES (10, 'Olivia', '110000000000000010', '13900000010', NULL);
INSERT INTO `userinfo` VALUES (11, 'Mark', '110000000000000011', '13900000011', '大连金州');
INSERT INTO `userinfo` VALUES (13, 'blazing_', '131122255555555555', '19322399999', NULL);

-- ----------------------------
-- View structure for v_cardinfo
-- ----------------------------
DROP VIEW IF EXISTS `v_cardinfo`;
CREATE ALGORITHM = UNDEFINED SQL SECURITY DEFINER VIEW `v_cardinfo` AS select `cardinfo`.`cardID` AS `cardID`,`cardinfo`.`curID` AS `curID`,`cardinfo`.`openDate` AS `openDate`,`cardinfo`.`openMoney` AS `openMoney`,`cardinfo`.`balance` AS `balance`,`cardinfo`.`pass` AS `pass`,`cardinfo`.`IsReportLoss` AS `IsReportLoss`,`cardinfo`.`customerID` AS `customerID`,`cardinfo`.`savingID` AS `savingID` from `cardinfo`;

-- ----------------------------
-- View structure for v_cardinfo_detail
-- ----------------------------
DROP VIEW IF EXISTS `v_cardinfo_detail`;
CREATE ALGORITHM = UNDEFINED SQL SECURITY DEFINER VIEW `v_cardinfo_detail` AS select `c`.`cardID` AS `cardID`,`c`.`curID` AS `curID`,`c`.`openDate` AS `openDate`,`c`.`openMoney` AS `openMoney`,`c`.`balance` AS `balance`,`c`.`IsReportLoss` AS `IsReportLoss`,`u`.`customerName` AS `customerName`,`d`.`savingName` AS `savingName` from ((`cardinfo` `c` join `userinfo` `u`) join `deposit` `d`) where ((`c`.`customerID` = `u`.`customerID`) and (`c`.`savingID` = `d`.`savingID`));

-- ----------------------------
-- View structure for v_deposit
-- ----------------------------
DROP VIEW IF EXISTS `v_deposit`;
CREATE ALGORITHM = UNDEFINED SQL SECURITY DEFINER VIEW `v_deposit` AS select `deposit`.`savingID` AS `savingID`,`deposit`.`savingName` AS `savingName`,`deposit`.`descrip` AS `descrip` from `deposit`;

-- ----------------------------
-- View structure for v_deposit_detail
-- ----------------------------
DROP VIEW IF EXISTS `v_deposit_detail`;
CREATE ALGORITHM = UNDEFINED SQL SECURITY DEFINER VIEW `v_deposit_detail` AS select `d`.`savingID` AS `savingID`,`d`.`savingName` AS `savingName`,`d`.`descrip` AS `descrip`,`c`.`cardID` AS `cardID`,`c`.`curID` AS `curID`,`c`.`balance` AS `balance`,`c`.`openDate` AS `openDate`,`c`.`IsReportLoss` AS `IsReportLoss`,`t`.`tradeID` AS `tradeID`,`t`.`tradeMoney` AS `tradeMoney`,`t`.`tradeDate` AS `tradeDate`,`t`.`remark` AS `remark`,`u`.`customerID` AS `customerID`,`u`.`customerName` AS `customerName` from (((`cardinfo` `c` join `deposit` `d`) join `userinfo` `u`) join `tradeinfo` `t`) where ((`c`.`savingID` = `d`.`savingID`) and (`c`.`customerID` = `u`.`customerID`) and (`c`.`cardID` = `t`.`cardID`));

-- ----------------------------
-- View structure for v_lostcards_detail
-- ----------------------------
DROP VIEW IF EXISTS `v_lostcards_detail`;
CREATE ALGORITHM = UNDEFINED SQL SECURITY DEFINER VIEW `v_lostcards_detail` AS select `c`.`cardID` AS `cardID`,`u`.`customerName` AS `customerName`,`c`.`openDate` AS `openDate`,`c`.`balance` AS `balance`,`c`.`IsReportLoss` AS `IsReportLoss`,max(`t`.`tradeDate`) AS `MAX(t.tradeDate)`,(to_days(now()) - to_days(max(`t`.`tradeDate`))) AS `DATEDIFF(NOW(), MAX(t.tradeDate))` from ((`cardinfo` `c` join `userinfo` `u`) join `tradeinfo` `t`) where ((`c`.`IsReportLoss` = '是') and (`c`.`customerID` = `u`.`customerID`) and (`c`.`cardID` = `t`.`cardID`)) group by `c`.`cardID`,`u`.`customerName`,`c`.`openDate`,`c`.`balance`,`c`.`IsReportLoss`;

-- ----------------------------
-- View structure for v_trade_detail
-- ----------------------------
DROP VIEW IF EXISTS `v_trade_detail`;
CREATE ALGORITHM = UNDEFINED SQL SECURITY DEFINER VIEW `v_trade_detail` AS select `t`.`tradeID` AS `tradeID`,`t`.`tradeDate` AS `tradeDate`,`t`.`tradeType` AS `tradeType`,`t`.`tradeMoney` AS `tradeMoney`,`t`.`remark` AS `remark`,`c`.`cardID` AS `cardID`,`c`.`balance` AS `balance`,`c`.`IsReportLoss` AS `IsReportLoss`,`d`.`savingName` AS `savingName`,`u`.`customerID` AS `customerID`,`u`.`customerName` AS `customerName`,`u`.`telephone` AS `telephone` from (((`tradeinfo` `t` join `cardinfo` `c`) join `deposit` `d`) join `userinfo` `u`) where ((`t`.`cardID` = `c`.`cardID`) and (`c`.`savingID` = `d`.`savingID`) and (`c`.`customerID` = `u`.`customerID`));

-- ----------------------------
-- View structure for v_tradeinfo
-- ----------------------------
DROP VIEW IF EXISTS `v_tradeinfo`;
CREATE ALGORITHM = UNDEFINED SQL SECURITY DEFINER VIEW `v_tradeinfo` AS select `tradeinfo`.`tradeID` AS `tradeID`,`tradeinfo`.`cardID` AS `cardID`,`tradeinfo`.`tradeDate` AS `tradeDate`,`tradeinfo`.`tradeType` AS `tradeType`,`tradeinfo`.`tradeMoney` AS `tradeMoney`,`tradeinfo`.`remark` AS `remark` from `tradeinfo`;

-- ----------------------------
-- View structure for v_userinfo
-- ----------------------------
DROP VIEW IF EXISTS `v_userinfo`;
CREATE ALGORITHM = UNDEFINED SQL SECURITY DEFINER VIEW `v_userinfo` AS select `userinfo`.`customerID` AS `customerID`,`userinfo`.`customerName` AS `customerName`,`userinfo`.`PID` AS `PID`,`userinfo`.`telephone` AS `telephone`,`userinfo`.`address` AS `address` from `userinfo`;

-- ----------------------------
-- Procedure structure for transferMoney
-- ----------------------------
DROP PROCEDURE IF EXISTS `transferMoney`;
delimiter ;;
CREATE PROCEDURE `transferMoney`(IN fromCard CHAR(16),   -- 转出卡号
    IN toCard CHAR(16),     -- 转入卡号
    IN amount DECIMAL(13,2), -- 转账金额
    OUT resultMsg VARCHAR(255))
proc:BEGIN
    DECLARE fromBalance DECIMAL(13,2); -- 转出卡余额
    DECLARE fromIsLost VARCHAR(2);     -- 转出卡挂失状态
    DECLARE toIsLost VARCHAR(2);       -- 转入卡挂失状态
		-- 转账前后余额
		DECLARE fromOldBalance DECIMAL(13,2);
		DECLARE toOldBalance DECIMAL(13,2);
		DECLARE fromNewBalance DECIMAL(13,2);
		DECLARE toNewBalance DECIMAL(13,2);


    -- 异常处理：出现错误自动回滚事务
    DECLARE EXIT HANDLER FOR SQLEXCEPTION 
		BEGIN
				GET DIAGNOSTICS CONDITION 1 @sqlstate = RETURNED_SQLSTATE, 
				@errno = MYSQL_ERRNO, @text = MESSAGE_TEXT;
				SET resultMsg = CONCAT('❌ 转账失败，错误码:', @errno, ' 详细信息:', @text);
				SET @is_transfer = NULL;
				ROLLBACK;
		END;
		
    -- 基础检查：不能给自己转账
    IF fromCard = toCard THEN
        SET resultMsg = '❌ 转账失败：不能给自己转账';
        LEAVE proc;
    END IF;

    -- 基础检查：金额必须大于0
    IF amount <= 0 THEN
        SET resultMsg = '❌ 转账金额必须大于0';
        LEAVE proc;
    END IF;
		
    -- 开始事务
    START TRANSACTION;
		
		SET @is_transfer = TRUE;  -- 设置变量，标记为转账操作

		-- 插入备份！
		INSERT INTO cardInfo_backup (cardID, balance, openMoney, IsReportLoss , backupType)
		SELECT cardID, balance, openMoney, IsReportLoss , '转账前'
		FROM cardInfo
		WHERE cardID IN (fromCard, toCard);
		
		-- 检查转出卡（加锁）
    SELECT balance, IsReportLoss INTO fromBalance, fromIsLost 
    FROM cardInfo 
    WHERE cardID = fromCard 
    FOR UPDATE; -- 行级锁防止并发问题

    -- 转出卡不存在
    IF fromBalance IS NULL THEN
        SET resultMsg = '❌ 转出卡不存在';
        ROLLBACK;
				SET @is_transfer = NULL;
        LEAVE proc;
    END IF;

    -- 转出卡已挂失
    IF fromIsLost = '是' THEN
        SET resultMsg = '❌ 转出卡已挂失';
        ROLLBACK;
				SET @is_transfer = NULL;
        LEAVE proc;
    END IF;
		
				
		-- 卡余额至少1元
		IF fromBalance - amount < 1 THEN
				SET resultMsg = '❌ 转出卡余额不足，余额必须保持至少1元';
				ROLLBACK;
				SET @is_transfer = NULL;
				LEAVE proc;
		END IF;

    -- 检查转入卡（加锁）
    SELECT IsReportLoss INTO toIsLost 
    FROM cardInfo 
    WHERE cardID = toCard 
    FOR UPDATE; -- 行级锁防止并发问题

    -- 转入卡不存在
    IF toIsLost IS NULL THEN
        SET resultMsg = '❌ 转入卡不存在';
        ROLLBACK;
				SET @is_transfer = NULL;
        LEAVE proc;
    END IF;

    -- 转入卡已挂失
    IF toIsLost = '是' THEN
        SET resultMsg = '❌ 转入卡已挂失';
        ROLLBACK;
				SET @is_transfer = NULL;
        LEAVE proc;
    END IF;

    -- ========== 执行实际转账操作 ==========
		
		-- 查询转账前余额
    SELECT balance INTO fromOldBalance FROM cardInfo WHERE cardID = fromCard;
    SELECT balance INTO toOldBalance FROM cardInfo WHERE cardID = toCard;
    
    -- 1. 从转出卡扣款
    UPDATE cardInfo 
    SET balance = balance - amount 
    WHERE cardID = fromCard;
    -- 2. 记录转出交易
    INSERT INTO tradeInfo(cardID, tradeType, tradeMoney, remark)
    VALUES(fromCard, '支取', amount, CONCAT('转账至卡号:', toCard));

    -- 3. 向转入卡加款
    UPDATE cardInfo 
    SET balance = balance + amount 
    WHERE cardID = toCard;
    -- 4. 记录转入交易
    INSERT INTO tradeInfo(cardID, tradeType, tradeMoney, remark)
    VALUES(toCard, '存入', amount, CONCAT('转账来自卡号:', fromCard));
		
		 -- 查询转账后余额
    SELECT balance INTO fromNewBalance FROM cardInfo WHERE cardID = fromCard;
    SELECT balance INTO toNewBalance FROM cardInfo WHERE cardID = toCard;

    -- 提交事务
    COMMIT;
		SET @is_transfer = NULL;  -- 清除标记

    -- 返回成功信息
		SET resultMsg = CONCAT(
        '✅ 转账成功 金额:', amount,
        '，转出卡:', fromCard, '（原余额：', fromOldBalance, ' → 现余额：', fromNewBalance, '）',
        '，转入卡:', toCard, '（原余额：', toOldBalance, ' → 现余额：', toNewBalance, '）'
    );
END
;;
delimiter ;

-- ----------------------------
-- Triggers structure for table cardinfo
-- ----------------------------
DROP TRIGGER IF EXISTS `cardInfo_update`;
delimiter ;;
CREATE TRIGGER `cardInfo_update` AFTER UPDATE ON `cardinfo` FOR EACH ROW BEGIN
    DECLARE diff DECIMAL(13,2);

    -- 只有非转账时触发
    IF IFNULL(@is_transfer, 0) = 0 AND (OLD.IsReportLoss IN ('否', '0')) THEN
        -- 备份原始数据
        INSERT INTO cardInfo_backup (cardID, balance, openMoney, IsReportLoss, backupType)
        VALUES (OLD.cardID, OLD.balance, OLD.openMoney, OLD.IsReportLoss, '触发器备份');

        -- 计算余额变化
        SET diff = NEW.balance - OLD.balance;

        IF diff > 0 THEN
            INSERT INTO tradeInfo(cardID, tradeType, tradeMoney, remark)
            VALUES (NEW.cardID, '存入', diff, '触发器自动记录存入');
        ELSEIF diff < 0 THEN
            INSERT INTO tradeInfo(cardID, tradeType, tradeMoney, remark)
            VALUES (NEW.cardID, '支取', ABS(diff), '触发器自动记录支取');
        END IF;
    END IF;
END
;;
delimiter ;

-- ----------------------------
-- Triggers structure for table userinfo
-- ----------------------------
DROP TRIGGER IF EXISTS `auto_open_card`;
delimiter ;;
CREATE TRIGGER `auto_open_card` AFTER INSERT ON `userinfo` FOR EACH ROW BEGIN
    DECLARE newCardID CHAR(16);
    
    -- 构造卡号：10103576 + customerID 补足8位
    SET newCardID = CONCAT('10103576', LPAD(NEW.customerID, 8, '0'));

    -- 插入银行卡记录
    INSERT INTO cardInfo (
        cardID, curID, openDate, openMoney, balance, pass, IsReportLoss, customerID, savingID
    ) VALUES (
        newCardID, 'RMB', NOW(), 1.00, 1.00, '888888', '否', NEW.customerID, 1
    );
END
;;
delimiter ;

SET FOREIGN_KEY_CHECKS = 1;
