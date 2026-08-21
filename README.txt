SMART FACE ATTENDANCE SYSTEM
An AI-powered Face Recognition Attendance System built using Python, OpenCV, KNN, and Streamlit. The system captures facial data, recognizes individuals in real time, and automatically records attendance with date and time.


PROJECT OVERVIEW

The Smart Face Attendance System automates the traditional attendance process using Computer Vision and Machine Learning.

Instead of manually recording attendance, the system uses a webcam to detect and recognize a person's face. Once the face is successfully recognized, the system records the person's name, date, and timestamp in a CSV file.

A Streamlit web interface is provided to visualize and monitor attendance records.


OBJECTIVES

- Automate the attendance marking process.
- Use face recognition for real-time identification.
- Reduce manual attendance work.
- Maintain timestamped digital attendance records.
- Provide an interactive dashboard for monitoring attendance.


TECHNOLOGIES USED

- Python: Core programming language
- OpenCV: Face detection, webcam access, and image processing
- KNN: Face recognition and classification
- NumPy: Numerical and array operations
- Pandas: Data processing and attendance management
- Pickle: Saving and loading trained model/data
- Streamlit: Interactive web interface
- CSV: Attendance record storage


SYSTEM WORKFLOW

The system flow begins at the webcam, which captures a face image. OpenCV performs face detection on the frame, followed by feature extraction. The extracted features are passed to the KNN face recognition step. If the face is matched, attendance is marked with the person's name, date, and time and written to the CSV file, which feeds the Streamlit dashboard. If the face is not matched, it is treated as unknown.


HOW THE SYSTEM WORKS

1. Face Data Collection
The system uses a webcam to capture facial images of registered users. Multiple images can be collected for each person to provide different samples of their face. The collected facial data is stored for later recognition.

2. Face Detection
OpenCV processes the webcam frames and detects faces. The system continuously analyzes the camera feed and identifies the region containing a face.

3. Face Recognition Using KNN
The detected face is converted into a numerical representation. The K-Nearest Neighbors (KNN) algorithm compares this representation with previously stored facial data. KNN identifies the person based on the nearest matching samples.

4. Real-Time Recognition
During attendance, the webcam continuously captures frames. When a registered face is detected and recognized, the corresponding person's identity is obtained.

5. Attendance Marking
After successful recognition, the system records the person's name, date, and time. The information is stored in a CSV file. The system can also provide voice feedback after attendance is successfully recorded.

6. Streamlit Dashboard
The Streamlit interface provides a simple web-based interface for interacting with the system and viewing attendance records. The attendance data can be monitored without manually opening the CSV file.


SUGGESTED PROJECT STRUCTURE

- app.py: main Streamlit application
- add_faces.py: collects and stores facial data
- test.py: runs real-time recognition and attendance marking
- data/face_data.pkl: stored facial data model
- Attendance/Attendance.csv: attendance records
- requirements.txt, README.md, .gitignore

The exact filenames may differ depending on the implementation.


INSTALLATION

1. Clone the repository
   git clone https://github.com/yourusername/smart-face-attendance-system.git

2. Navigate to the project
   cd smart-face-attendance-system

3. Create a virtual environment
   python -m venv venv
   Activate it on Windows: venv\Scripts\activate

4. Install dependencies
   pip install opencv-python numpy pandas scikit-learn streamlit

If the project uses additional packages for voice feedback or other functionality, install those as well.


RUNNING THE PROJECT

Start the Streamlit application with: streamlit run app.py

The application will open in the browser. Make sure the computer has a working webcam.


ATTENDANCE FORMAT

Attendance records are stored in CSV format with columns for Name, Date, and Time.

Example:
Name,Date,Time
Sarthak,21-08-2026,09:32:15
Rahul,21-08-2026,09:35:21
Priya,21-08-2026,09:37:44


MACHINE LEARNING CONCEPT

K-Nearest Neighbors
KNN is a supervised machine learning algorithm used for classification. For a new face, facial features are obtained, the distance between the new sample and stored samples is calculated, the nearest K samples are selected, and the majority class among those neighbors determines the predicted identity.

For example, if the nearest neighbors returned are Person A, Person A, Person B, Person A, and Person C, the majority class is Person A, and the new face is recognized as Person A.


IMPORTANT CONSIDERATIONS

Face recognition performance can vary depending on the following factors:

- Lighting conditions
- Camera quality
- Face angle
- Distance from the camera
- Number and quality of training samples
- Changes in appearance

Therefore, the system should be tested under different real-world conditions before being used in production.


KEY FEATURES

- Real-time face detection
- Machine-learning-based face recognition
- Automatic attendance marking
- Date and time recording
- CSV-based attendance storage
- Streamlit web interface
- Real-time attendance monitoring
- Voice feedback
- Contactless attendance process


FUTURE ENHANCEMENTS

The system can be further improved by adding:

- Database integration using MySQL or PostgreSQL
- User authentication
- Admin dashboard
- Attendance analytics and charts
- Email and SMS notifications
- Multiple-camera support
- Cloud deployment
- Better face recognition models
- Anti-spoofing and liveness detection
- Export attendance reports to Excel or PDF


PROJECT USE CASE

This project can be used in schools, colleges, universities, offices, training institutes, workshops, and events. It demonstrates the practical application of Machine Learning, Computer Vision, Python, and Web Development.


AUTHOR

Sarthak Kulkarni
B.E. Computer Science Engineering

Skills Demonstrated
- Python
- Machine Learning
- Computer Vision
- OpenCV
- KNN
- NumPy
- Pandas
- Streamlit
- Data Processing


LICENSE

This project is developed for educational and academic purposes.
