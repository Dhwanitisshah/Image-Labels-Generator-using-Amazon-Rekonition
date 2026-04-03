# AI Vision Pro: Image Label Generator

An interactive web application built with **Streamlit** and **Amazon Rekognition** that automatically detects objects, scenes, and activities in images.

![Project Preview](assets/Final%20Result.png)

## 🚀 Features

- **Real-time Object Detection**: Identifies multiple objects with confidence scores.
- **Bounding Box Visualization**: Automatically draws labeled boxes around detected objects.
- **Multiple Input Methods**:
  - **Upload**: Upload images from your local machine.
  - **Random Image**: Fetch a random image from the web for testing.
  - **Webcam**: Capture live photos directly from your browser.
- **Modern UI**: Clean, responsive interface built with Streamlit.
- **Confidence Thresholds**: Filter results based on detection accuracy.

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **AI Service**: Amazon Rekognition
- **Language**: Python
- **Libraries**: Boto3, Pillow (PIL), Requests

## 📋 Prerequisites

1. **AWS Account**: You need an active AWS account.
2. **IAM User**: Create an IAM user with `AmazonRekognitionFullAccess` permissions.
3. **AWS Credentials**: Obtain your `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`.

## ⚙️ Setup & Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Dhwanitisshah/Image-Labels-Generator-using-Amazon-Rekonition.git
   cd Image-Labels-Generator-using-Amazon-Rekonition
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure AWS Credentials**:
   You can configure credentials using the AWS CLI:
   ```bash
   aws configure
   ```
   Or create a local `.streamlit/secrets.toml` file:
   ```toml
   AWS_ACCESS_KEY_ID = "your_access_key"
   AWS_SECRET_ACCESS_KEY = "your_secret_key"
   AWS_REGION = "ap-south-1"
   ```
   `.streamlit/` is already ignored by Git, so this file will not be committed.

4. **Run the application**:
   ```bash
   streamlit run app_streamlit.py
   ```

## 📦 Deployment Notes

- The included `Procfile` is ready for platforms that expect a web process entry.
- Make sure your deployment environment provides `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and `AWS_REGION`, or an IAM role with Rekognition access.

## 📸 Screenshots

- **Input Panel**: Choose between Upload, Random, or Webcam.
- **Analysis Results**: View the image with bounding boxes and a detailed breakdown of detected labels with confidence percentages.

## 🛡️ License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Dhwanit Shah**
- GitHub: [@Dhwanitisshah](https://github.com/Dhwanitisshah)
- LinkedIn: [Dhwanit Shah](https://www.linkedin.com/in/dhwanit-shah/)

---
*Note: This project was created for educational purposes to demonstrate the integration of AWS AI services with Python web frameworks.*
