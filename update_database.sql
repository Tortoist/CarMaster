ALTER TABLE appoinments ADD COLUMN appointment_date DATE;
ALTER TABLE appoinments ADD COLUMN appointment_time TEXT;


UPDATE appoinments SET appointment_date = date('now'), appointment_time = '10:00' WHERE appointment_date IS NULL;

ALTER TABLE services_list ADD COLUMN description TEXT;