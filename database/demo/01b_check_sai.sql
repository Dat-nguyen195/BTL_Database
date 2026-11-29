-- 1.1 | Lab only. Run each line separately. Both writes must fail.
SELECT MaMay, TrangThaiMay, MaNhomMay FROM MAY_TRAM WHERE MaMay='M01';
UPDATE MAY_TRAM SET TrangThaiMay='INVALID' WHERE MaMay='M01'; -- 3819 CHECK
UPDATE MAY_TRAM SET MaNhomMay='ZZ_NO' WHERE MaMay='M01'; -- FK SQLSTATE 23000: lab 1216 on MySQL 8.0.46; owner 1452
SELECT MaMay, TrangThaiMay, MaNhomMay FROM MAY_TRAM WHERE MaMay='M01';
