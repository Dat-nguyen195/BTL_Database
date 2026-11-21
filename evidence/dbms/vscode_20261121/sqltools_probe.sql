-- SQLTools 0.28.6 / MySQL driver 0.6.7 / server 8.4.13.
-- Each numbered group was selected separately. Use the lab connection.
-- 1. Run the two statements and then re-run the SELECT alone.
SET @btl2_probe=219;
SELECT CONNECTION_ID() AS SessionId, @btl2_probe AS ProbeValue;

-- 2. Select this group alone. It is expected to fail in SQLTools.
DELIMITER $$
SELECT 219$$
DELIMITER ;

-- 3. Select all three statements, expect the middle statement to fail.
SET @btl2_failure_probe=1;
SELECT NoSuchColumn FROM KHU_VUC;
SET @btl2_failure_probe=3;
-- Separate selection after the error. It observed 1, not 3.
SELECT @btl2_failure_probe AS ProbeAfterError;

-- 4. First selection. Requires M01 on a disposable lab schema.
START TRANSACTION;
UPDATE MAY_TRAM SET TenMay='SQLTools TX probe' WHERE MaMay='M01';
SELECT CONNECTION_ID() AS SessionId,TenMay FROM MAY_TRAM WHERE MaMay='M01';
-- Separate selection, and compare with SELECT on a separate mysql CLI connection.
SELECT CONNECTION_ID() AS SessionId,TenMay FROM MAY_TRAM WHERE MaMay='M01';
-- Third selection to roll back, and then read on the same SQLTools connection.
ROLLBACK;
SELECT CONNECTION_ID() AS SessionId,TenMay FROM MAY_TRAM WHERE MaMay='M01';
