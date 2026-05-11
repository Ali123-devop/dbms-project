-- ========================================
-- HOSPITAL MANAGEMENT SYSTEM
-- Microsoft SQL Server Database
-- DBMS University Project
-- ========================================

-- Create Database
IF DB_ID('HospitalDB') IS NOT NULL
    DROP DATABASE HospitalDB;
GO

CREATE DATABASE HospitalDB;
GO

USE HospitalDB;
GO

-- ========================================
-- TABLE 1: PATIENTS
-- ========================================
CREATE TABLE Patients (
    PatientID INT IDENTITY(1,1) PRIMARY KEY,
    PatientName NVARCHAR(100) NOT NULL,
    Age INT NOT NULL CHECK (Age BETWEEN 1 AND 150),
    Gender NVARCHAR(10) NOT NULL CHECK (Gender IN ('Male', 'Female', 'Other')),
    Phone NVARCHAR(15) NOT NULL UNIQUE,
    Address NVARCHAR(MAX),
    BloodGroup NVARCHAR(5) CHECK (BloodGroup IN ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')),
    Email NVARCHAR(100),
    RegistrationDate DATE DEFAULT GETDATE(),
    MedicalHistory NVARCHAR(MAX),
    EmergencyContact NVARCHAR(15),
    INDEX IX_Patient_Name (PatientName),
    INDEX IX_Patient_Phone (Phone)
);
GO

-- ========================================
-- TABLE 2: DOCTORS
-- ========================================
CREATE TABLE Doctors (
    DoctorID INT IDENTITY(1,1) PRIMARY KEY,
    DoctorName NVARCHAR(100) NOT NULL,
    Specialization NVARCHAR(100) NOT NULL,
    Phone NVARCHAR(15) NOT NULL UNIQUE,
    Email NVARCHAR(100) UNIQUE,
    Qualification NVARCHAR(200) NOT NULL,
    ExperienceYears INT CHECK (ExperienceYears >= 0),
    ConsultationFee DECIMAL(10, 2) NOT NULL CHECK (ConsultationFee > 0),
    AvailableDays NVARCHAR(100),
    JoiningDate DATE DEFAULT GETDATE(),
    INDEX IX_Doctor_Specialization (Specialization),
    INDEX IX_Doctor_Name (DoctorName)
);
GO

-- ========================================
-- TABLE 3: APPOINTMENTS
-- ========================================
CREATE TABLE Appointments (
    AppointmentID INT IDENTITY(1,1) PRIMARY KEY,
    PatientID INT NOT NULL,
    DoctorID INT NOT NULL,
    AppointmentDate DATE NOT NULL,
    AppointmentTime TIME NOT NULL,
    Status NVARCHAR(20) DEFAULT 'Scheduled' CHECK (Status IN ('Scheduled', 'Completed', 'Cancelled')),
    Symptoms NVARCHAR(MAX),
    Diagnosis NVARCHAR(MAX),
    Prescription NVARCHAR(MAX),
    CreatedAt DATETIME DEFAULT GETDATE(),
    FOREIGN KEY (PatientID) REFERENCES Patients(PatientID) ON DELETE CASCADE,
    FOREIGN KEY (DoctorID) REFERENCES Doctors(DoctorID),
    INDEX IX_Appointment_Date (AppointmentDate),
    INDEX IX_Appointment_Status (Status),
    CONSTRAINT UQ_Appointment_Slot UNIQUE (DoctorID, AppointmentDate, AppointmentTime)
);
GO

-- ========================================
-- TABLE 4: MEDICINES
-- ========================================
CREATE TABLE Medicines (
    MedicineID INT IDENTITY(1,1) PRIMARY KEY,
    MedicineName NVARCHAR(100) NOT NULL,
    Category NVARCHAR(50),
    Manufacturer NVARCHAR(100),
    UnitPrice DECIMAL(10, 2) NOT NULL CHECK (UnitPrice > 0),
    StockQuantity INT NOT NULL DEFAULT 0 CHECK (StockQuantity >= 0),
    ExpiryDate DATE,
    Description NVARCHAR(MAX),
    ReorderLevel INT DEFAULT 10,
    INDEX IX_Medicine_Name (MedicineName),
    INDEX IX_Medicine_Category (Category)
);
GO

-- ========================================
-- TABLE 5: BILLING
-- ========================================
CREATE TABLE Billing (
    BillID INT IDENTITY(1,1) PRIMARY KEY,
    PatientID INT NOT NULL,
    AppointmentID INT,
    ConsultationFee DECIMAL(10, 2) DEFAULT 0,
    MedicineCharges DECIMAL(10, 2) DEFAULT 0,
    LabCharges DECIMAL(10, 2) DEFAULT 0,
    RoomCharges DECIMAL(10, 2) DEFAULT 0,
    TotalAmount DECIMAL(10, 2) NOT NULL CHECK (TotalAmount >= 0),
    PaymentStatus NVARCHAR(20) DEFAULT 'Pending' CHECK (PaymentStatus IN ('Paid', 'Pending', 'Partial')),
    PaymentMethod NVARCHAR(50),
    BillDate DATE DEFAULT GETDATE(),
    Discount DECIMAL(10, 2) DEFAULT 0,
    FOREIGN KEY (PatientID) REFERENCES Patients(PatientID) ON DELETE CASCADE,
    FOREIGN KEY (AppointmentID) REFERENCES Appointments(AppointmentID) ON DELETE NO ACTION,
    INDEX IX_Billing_Status (PaymentStatus),
    INDEX IX_Billing_Date (BillDate)
);
GO

-- ========================================
-- TABLE 6: PHARMACY SALES
-- ========================================
CREATE TABLE PharmacySales (
    SaleID INT IDENTITY(1,1) PRIMARY KEY,
    PatientID INT NOT NULL,
    MedicineID INT NOT NULL,
    Quantity INT NOT NULL CHECK (Quantity > 0),
    UnitPrice DECIMAL(10, 2) NOT NULL,
    TotalPrice DECIMAL(10, 2) NOT NULL,
    SaleDate DATE DEFAULT GETDATE(),
    PrescriptionRequired BIT DEFAULT 1,
    PrescribedByDoctorID INT,
    FOREIGN KEY (PatientID) REFERENCES Patients(PatientID) ON DELETE CASCADE,
    FOREIGN KEY (MedicineID) REFERENCES Medicines(MedicineID),
    FOREIGN KEY (PrescribedByDoctorID) REFERENCES Doctors(DoctorID) ON DELETE SET NULL,
    INDEX IX_Sale_Date (SaleDate)
);
GO

-- ========================================
-- SAMPLE DATA (Impressive for Demo!)
-- ========================================

-- Insert Doctors
INSERT INTO Doctors (DoctorName, Specialization, Phone, Email, Qualification, ExperienceYears, ConsultationFee, AvailableDays) VALUES
('Dr. Rajesh Kumar', 'Cardiologist', '9876543210', 'rajesh.kumar@hospital.com', 'MBBS, MD Cardiology, FACC', 15, 1500.00, 'Monday-Saturday'),
('Dr. Priya Sharma', 'Pediatrician', '9876543211', 'priya.sharma@hospital.com', 'MBBS, MD Pediatrics, DCH', 10, 1000.00, 'Monday-Friday'),
('Dr. Amit Patel', 'Orthopedic Surgeon', '9876543212', 'amit.patel@hospital.com', 'MBBS, MS Orthopedics', 12, 1200.00, 'Tuesday-Sunday'),
('Dr. Sneha Reddy', 'Dermatologist', '9876543213', 'sneha.reddy@hospital.com', 'MBBS, MD Dermatology', 8, 900.00, 'Monday-Saturday'),
('Dr. Vikram Singh', 'General Physician', '9876543214', 'vikram.singh@hospital.com', 'MBBS, DNB Family Medicine', 20, 500.00, 'Monday-Sunday');
GO

-- Insert Medicines
INSERT INTO Medicines (MedicineName, Category, Manufacturer, UnitPrice, StockQuantity, ExpiryDate, Description, ReorderLevel) VALUES
('Paracetamol 500mg', 'Painkiller', 'PharmaCorp India Ltd', 5.00, 500, '2026-12-31', 'For fever and mild to moderate pain relief', 50),
('Amoxicillin 250mg', 'Antibiotic', 'MediLife Pharmaceuticals', 15.00, 300, '2026-06-30', 'Treatment of bacterial infections', 30),
('Cough Syrup 100ml', 'Cold & Flu', 'HealthPlus Ltd', 80.00, 150, '2025-12-31', 'Relief from cough, cold and congestion', 20),
('Insulin 100IU/ml', 'Diabetes', 'DiabCare Pharma', 350.00, 100, '2026-03-31', 'For diabetes mellitus management', 15),
('Aspirin 75mg', 'Blood Thinner', 'CardioMed', 8.00, 400, '2027-01-31', 'Prevents blood clot formation', 40),
('Vitamin D3 60K IU', 'Supplement', 'VitaHealth', 120.00, 200, '2026-09-30', 'Bone health and immunity booster', 25),
('Ciprofloxacin 500mg', 'Antibiotic', 'MediLife', 25.00, 250, '2026-08-15', 'Broad spectrum antibiotic', 35),
('Omeprazole 20mg', 'Antacid', 'GastroCare', 12.00, 350, '2026-10-31', 'Reduces stomach acid production', 45);
GO

-- Insert Patients
INSERT INTO Patients (PatientName, Age, Gender, Phone, Address, BloodGroup, Email, MedicalHistory, EmergencyContact) VALUES
('Rahul Verma', 35, 'Male', '9123456789', 'Flat 301, Silver Heights, MG Road, Andheri West, Mumbai - 400058', 'O+', 'rahul.verma@example.com', 'Hypertension (controlled with medication since 2020)', '9123456790'),
('Anita Desai', 28, 'Female', '9123456791', 'B-456, Green Park Apartments, Connaught Place, New Delhi - 110001', 'A+', 'anita.desai@example.com', 'No significant medical history', '9123456792'),
('Suresh Patel', 45, 'Male', '9123456793', 'House 789, Brigade Road, Indiranagar, Bangalore - 560001', 'B+', 'suresh.patel@example.com', 'Type 2 Diabetes Mellitus (on insulin therapy)', '9123456794'),
('Kavita Menon', 32, 'Female', '9123456795', '12/321, Anna Salai, T. Nagar, Chennai - 600017', 'AB+', 'kavita.menon@example.com', 'Bronchial Asthma (uses salbutamol inhaler)', '9123456796'),
('Arjun Singh', 50, 'Male', '9123456797', 'Plot 654, Civil Lines, Model Town, Ludhiana - 141001', 'O-', 'arjun.singh@example.com', 'Osteoarthritis of knee joints', '9123456798');
GO

-- Insert Appointments
INSERT INTO Appointments (PatientID, DoctorID, AppointmentDate, AppointmentTime, Status, Symptoms, Diagnosis, Prescription) VALUES
(1, 1, '2025-01-20', '10:00:00', 'Scheduled', 'Chest discomfort, breathlessness on exertion', NULL, NULL),
(2, 2, '2025-01-20', '11:00:00', 'Completed', 'Child has fever (102°F) and runny nose', 'Acute viral upper respiratory tract infection', 'Paracetamol 250mg suspension 5ml TDS for 3 days, Rest and adequate fluid intake'),
(3, 5, '2025-01-21', '14:00:00', 'Scheduled', 'Routine annual health checkup', NULL, NULL),
(4, 3, '2025-01-22', '09:00:00', 'Scheduled', 'Severe right knee pain, difficulty in walking', NULL, NULL),
(5, 4, '2025-01-22', '15:00:00', 'Scheduled', 'Skin rash on forearms, itching', NULL, NULL);
GO

-- Insert Billing
INSERT INTO Billing (PatientID, AppointmentID, ConsultationFee, MedicineCharges, LabCharges, RoomCharges, TotalAmount, PaymentStatus, PaymentMethod) VALUES
(2, 2, 1000.00, 150.00, 500.00, 0.00, 1650.00, 'Paid', 'Cash'),
(1, 1, 1500.00, 0.00, 800.00, 0.00, 2300.00, 'Pending', NULL),
(3, 3, 500.00, 350.00, 0.00, 0.00, 850.00, 'Pending', NULL);
GO

-- Insert Pharmacy Sales
INSERT INTO PharmacySales (PatientID, MedicineID, Quantity, UnitPrice, TotalPrice, PrescribedByDoctorID) VALUES
(2, 1, 10, 5.00, 50.00, 2),
(2, 3, 1, 80.00, 80.00, 2),
(3, 4, 2, 350.00, 700.00, 5),
(1, 5, 10, 8.00, 80.00, 1);
GO

-- ========================================
-- VIEWS (Extra Marks Ke Liye!)
-- ========================================

CREATE VIEW vw_PatientAppointments AS
SELECT 
    a.AppointmentID,
    p.PatientName,
    p.Phone AS PatientPhone,
    d.DoctorName,
    d.Specialization,
    a.AppointmentDate,
    a.AppointmentTime,
    a.Status,
    a.Symptoms
FROM Appointments a
INNER JOIN Patients p ON a.PatientID = p.PatientID
INNER JOIN Doctors d ON a.DoctorID = d.DoctorID;
GO

CREATE VIEW vw_BillingSummary AS
SELECT 
    b.BillID,
    p.PatientName,
    b.TotalAmount,
    b.PaymentStatus,
    b.BillDate,
    b.ConsultationFee,
    b.MedicineCharges,
    b.LabCharges,
    b.RoomCharges
FROM Billing b
INNER JOIN Patients p ON b.PatientID = p.PatientID;
GO

CREATE VIEW vw_LowStockMedicines AS
SELECT 
    MedicineID,
    MedicineName,
    StockQuantity,
    ReorderLevel,
    ExpiryDate,
    CASE 
        WHEN StockQuantity <= ReorderLevel THEN 'LOW STOCK - Reorder Immediately'
        WHEN ExpiryDate <= DATEADD(DAY, 30, GETDATE()) THEN 'EXPIRING SOON - Clear Stock'
        ELSE 'OK'
    END AS AlertStatus
FROM Medicines
WHERE StockQuantity <= ReorderLevel OR ExpiryDate <= DATEADD(DAY, 30, GETDATE());
GO

-- ========================================
-- STORED PROCEDURES (Professor Ko Impress Karega!)
-- ========================================

CREATE PROCEDURE sp_BookAppointment
    @PatientID INT,
    @DoctorID INT,
    @AppointmentDate DATE,
    @AppointmentTime TIME,
    @Symptoms NVARCHAR(MAX)
AS
BEGIN
    INSERT INTO Appointments (PatientID, DoctorID, AppointmentDate, AppointmentTime, Symptoms)
    VALUES (@PatientID, @DoctorID, @AppointmentDate, @AppointmentTime, @Symptoms);
    
    SELECT 
        SCOPE_IDENTITY() AS AppointmentID,
        'Appointment booked successfully!' AS Message;
END;
GO

CREATE PROCEDURE sp_GenerateBill
    @PatientID INT,
    @AppointmentID INT = NULL,
    @ConsultationFee DECIMAL(10,2) = 0,
    @MedicineCharges DECIMAL(10,2) = 0,
    @LabCharges DECIMAL(10,2) = 0,
    @RoomCharges DECIMAL(10,2) = 0
AS
BEGIN
    DECLARE @Total DECIMAL(10,2);
    SET @Total = @ConsultationFee + @MedicineCharges + @LabCharges + @RoomCharges;
    
    INSERT INTO Billing (PatientID, AppointmentID, ConsultationFee, MedicineCharges, LabCharges, RoomCharges, TotalAmount)
    VALUES (@PatientID, @AppointmentID, @ConsultationFee, @MedicineCharges, @LabCharges, @RoomCharges, @Total);
    
    SELECT 
        SCOPE_IDENTITY() AS BillID,
        @Total AS TotalAmount,
        'Bill generated successfully!' AS Message;
END;
GO

CREATE PROCEDURE sp_GetDoctorSchedule
    @DoctorID INT,
    @Date DATE
AS
BEGIN
    SELECT 
        a.AppointmentTime,
        p.PatientName,
        p.Phone,
        a.Symptoms,
        a.Status
    FROM Appointments a
    INNER JOIN Patients p ON a.PatientID = p.PatientID
    WHERE a.DoctorID = @DoctorID 
    AND a.AppointmentDate = @Date
    ORDER BY a.AppointmentTime;
END;
GO

-- ========================================
-- TRIGGERS (Bonus Marks!)
-- ========================================

CREATE TRIGGER trg_UpdateMedicineStock
ON PharmacySales
AFTER INSERT
AS
BEGIN
    UPDATE m
    SET m.StockQuantity = m.StockQuantity - i.Quantity
    FROM Medicines m
    INNER JOIN inserted i ON m.MedicineID = i.MedicineID;
END;
GO

CREATE TRIGGER trg_PreventNegativeStock
ON PharmacySales
INSTEAD OF INSERT
AS
BEGIN
    IF EXISTS (
        SELECT 1
        FROM inserted i
        INNER JOIN Medicines m ON i.MedicineID = m.MedicineID
        WHERE m.StockQuantity < i.Quantity
    )
    BEGIN
        RAISERROR ('Insufficient stock! Cannot complete sale.', 16, 1);
        ROLLBACK TRANSACTION;
    END
    ELSE
    BEGIN
        INSERT INTO PharmacySales (PatientID, MedicineID, Quantity, UnitPrice, TotalPrice, PrescribedByDoctorID)
        SELECT PatientID, MedicineID, Quantity, UnitPrice, TotalPrice, PrescribedByDoctorID
        FROM inserted;
        
        UPDATE m
        SET m.StockQuantity = m.StockQuantity - i.Quantity
        FROM Medicines m
        INNER JOIN inserted i ON m.MedicineID = i.MedicineID;
    END
END;
GO

-- ========================================
-- VERIFICATION QUERIES
-- ========================================

PRINT '========================================';
PRINT '✅ DATABASE CREATED SUCCESSFULLY!';
PRINT '========================================';

SELECT 'Total Patients' AS Metric, COUNT(*) AS Count FROM Patients
UNION ALL
SELECT 'Total Doctors', COUNT(*) FROM Doctors
UNION ALL
SELECT 'Total Medicines', COUNT(*) FROM Medicines
UNION ALL
SELECT 'Scheduled Appointments', COUNT(*) FROM Appointments WHERE Status = 'Scheduled'
UNION ALL
SELECT 'Pending Bills', COUNT(*) FROM Billing WHERE PaymentStatus = 'Pending';
GO

-- Show all tables
SELECT TABLE_NAME 
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;
GO

PRINT '✅ Database ready for Hospital Management System!';
GO

select * from Patients