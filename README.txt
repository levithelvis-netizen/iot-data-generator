 IoT Fake Data Generator

 Requirements

Install these packages before running the program:

pip install wxPython faker pandas matplotlib numpy

Open a terminal in the folder containing `iot_generator_app.py` and run:

python iot_generator_app.py

## How to Use

1. Open the application.
2. Go to File -> Generate IoT to generate the fake IoT data.
3. After generation is complete, use:
   - File -> Save JSON
   - File -> Save CSV
4. Use the Statistics menu:
   - Descriptive
   - Plot A
   - Plot B
   - Plot C

- 1000 user records are generated.
- 1000 sensor records are generated per user.
- Dates range from Jan 1, 2015 until now.
- Time values are sampled every 6 hours.
- Outside temperature ranges from 70 to 95.
- Room temperature is less than outside temperature by 0 to 10 degrees.
- Outside humidity ranges from 50 to 95.
- Room humidity is less than outside humidity by 0 to 10.