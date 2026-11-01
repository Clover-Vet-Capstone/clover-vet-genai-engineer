# 🤖 Clover Vet — Gen-AI Engineer

> **Intent Classification & Generative AI for an AI-Powered Appointment Booking Chatbot**

## 📌 About This Repository

This repository contains the AI Engineering components developed for the **Clover Vet Capstone Project — A26-CS123**.

The AI system is designed to support the development of an intelligent chatbot that helps customers interact with Clover Vet Pamulang, particularly for appointment booking and initial inquiries about clinic services.

The development focuses on two main AI components:

- **Intent Classification:** Identifies customer message intentions and determines the appropriate conversation flow.
- **Generative AI:** Supports natural language understanding, information processing, and chatbot response generation.

By combining Machine Learning and Generative AI, the system aims to provide a more structured and flexible customer interaction experience while supporting the centralized appointment booking process.

## 🎯 AI Development Objectives

The AI Engineering development aims to:

- Develop an Intent Classification model to identify customer message categories.
- Determine appropriate chatbot flows based on customer intentions.
- Integrate Generative AI to support natural chatbot interactions.
- Support the appointment booking process through conversational interactions.
- Provide initial information about Clover Vet and its services.
- Integrate AI components with the application backend through an API.
- Evaluate the performance and reliability of the developed AI components.

## ❗ Problem Statement

Clover Vet currently receives appointment bookings through different channels, including WhatsApp with Google Forms and direct walk-in visits with manual data collection.

These separate processes create challenges in centralizing booking activities and managing appointment information efficiently.

To support the proposed centralized booking solution, an AI-powered chatbot is developed as a primary customer interaction channel.

However, a chatbot must be able to recognize different customer needs and respond appropriately. Customers may send messages related to appointment booking, clinic services, operating hours, prices, or requests to speak with an admin.

Without proper message understanding and handling, the chatbot may provide irrelevant responses or direct customers to inappropriate conversation flows.

Therefore, the AI system combines **Intent Classification and Generative AI** to support more structured and context-aware chatbot interactions.

## 💡 Proposed AI Solution

The proposed AI solution consists of two main components.

### 1. 🧠 Intent Classification

Intent Classification is a Machine Learning component responsible for identifying the intention behind customer messages.

It classifies incoming messages into predefined intent categories, allowing the chatbot system to determine the appropriate action or conversation flow.

#### Intent Categories

The initial intent categories include:

| Intent | Description |
|---|---|
| `sapaan` | Identifies greetings and conversation openers. |
| `booking` | Identifies customer requests related to appointment booking. |
| `tanya_layanan` | Identifies questions about clinic services and treatments. |
| `tanya_jam_lokasi` | Identifies questions about operating hours and clinic location. |
| `tanya_harga` | Identifies questions about service prices. |
| `darurat` | Identifies messages related to pet emergencies. |
| `minta_admin` | Identifies requests to speak with a clinic administrator. |
| `di_luar_konteks` | Identifies messages unrelated to the chatbot's intended scope. |

#### Model Development Approach

The Intent Classification model uses a text classification approach based on TF-IDF and Scikit-learn.

The development includes:

- Text preprocessing and normalization.
- Feature extraction using TF-IDF.
- Model training and comparison.
- Model evaluation and performance analysis.
- Confidence score evaluation and fallback handling.

The following algorithms are considered for model comparison:

- **Logistic Regression**
- **Linear Support Vector Machine (Linear SVM)**

The model produces two main outputs:

- **Intent Label:** The predicted category of the customer's message.
- **Confidence Score:** A score representing the model's confidence in its prediction.

These outputs are used by the chatbot system to determine the next appropriate action.

### 2. ✨ Generative AI Chatbot

Generative AI supports the chatbot's ability to process customer messages and generate natural language responses.

The system integrates **Google Gemini API** to support conversational interactions and selected language-processing tasks.

Its intended capabilities include:

- **Appointment Booking Assistance:** Helps collect appointment information through conversation.
- **Information Processing:** Supports the understanding and extraction of information provided by customers.
- **Service Information:** Helps respond to initial questions about Clover Vet and its services.
- **Conversational Responses:** Generates responses based on the context and requirements of the conversation.
- **Fallback Support:** Supports appropriate responses when the chatbot cannot handle a message through its predefined flow.

Generative AI is used selectively based on the intent and requirements of each conversation. Not every customer message requires a generative AI response.

## 🔄 AI System Workflow

The following workflow describes how Intent Classification and Generative AI support chatbot interactions.

1. **Customer Message:** The customer sends a message through the chatbot.
2. **Text Preprocessing:** The incoming message is normalized before classification.
3. **Intent Classification:** The model predicts the customer's intent and generates a confidence score.
4. **Intent Routing:** The application backend determines the appropriate conversation flow based on the predicted intent.
5. **Chatbot Processing:** The system executes the corresponding action, such as greeting the customer, answering an inquiry, starting a booking flow, or requesting admin assistance.
6. **Generative AI Processing:** Gemini API is used when generative language processing is required.
7. **Response Generation:** The chatbot provides an appropriate response to the customer.
8. **Booking Data Processing:** For booking requests, the collected information is passed to the backend for validation and further processing.

### Intent Handling Overview

The chatbot uses different handling strategies depending on the predicted intent.

| Intent | Handling Strategy |
|---|---|
| `sapaan` | Provides a greeting and available options. |
| `booking` | Starts the appointment booking flow and supports information collection. |
| `tanya_layanan` | Provides information based on available clinic information. |
| `tanya_jam_lokasi` | Provides predefined operating hours and location information. |
| `tanya_harga` | Directs the customer to the clinic administrator for price information. |
| `darurat` | Provides emergency guidance and directs the customer to contact or visit the clinic. |
| `minta_admin` | Directs the conversation to an administrator. |
| `di_luar_konteks` | Provides a polite response and redirects the conversation to the chatbot's supported topics. |

**Note:** The backend manages intent routing and application logic. Intent Classification itself is responsible for predicting the message category, not executing the booking process or generating chatbot responses.

## 🏗️ System Architecture

The AI components are designed to work alongside the main application backend.

The general architecture consists of:

- **Intent Classification API:** Receives customer messages and returns predicted intent labels and confidence scores.
- **Application Backend:** Handles routing, booking logic, validation, and communication between system components.
- **Generative AI Integration:** Connects to Gemini API when language-processing or response-generation capabilities are required.
- **Database:** Stores relevant application data, including booking information and conversation history.

The Intent Classification model is developed using Python and exposed through FastAPI, allowing the Node.js application backend to communicate with the model through an API.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | AI model development and implementation. |
| Scikit-learn | Machine Learning model development. |
| TF-IDF | Text feature extraction. |
| Logistic Regression | Intent Classification algorithm. |
| Linear SVM | Intent Classification comparison algorithm. |
| Joblib | Model and pipeline serialization. |
| FastAPI | Exposing the Intent Classification model through an API. |
| Gemini API | Generative AI integration. |
| Swagger / OpenAPI | API documentation and exploration. |
| pytest | Automated testing. |

## 📊 Model Evaluation

The Intent Classification model will be evaluated to measure its ability to identify customer message categories accurately.

The evaluation process includes:

- Comparing Logistic Regression and Linear SVM.
- Evaluating model performance using a test dataset.
- Measuring precision, recall, and F1-score.
- Analyzing performance across individual intent categories.
- Considering class distribution and potential data imbalance.
- Determining an appropriate confidence threshold for fallback handling.

The evaluation results will be documented to support model selection and further improvements.

## 🧪 Dataset and Data Usage

The AI development uses **dummy datasets** prepared for model training, validation, and testing.

The datasets are designed based on the customer interaction scenarios and information requirements relevant to Clover Vet.

They are used to support:

- Intent Classification model development.
- Text preprocessing and feature extraction.
- Model training and evaluation.
- Simulation of customer messages and chatbot interactions.

No real historical customer conversations or sensitive patient information are used in the development dataset.

## 📦 Key Deliverables

The planned AI Engineering deliverables include:

### 🧠 Intent Classification
- Intent classification dataset.
- Text preprocessing and normalization implementation.
- TF-IDF feature extraction pipeline.
- Trained classification model.
- Model comparison and evaluation results.
- Serialized model artifacts.
- Model documentation.

### ✨ Generative AI
- Gemini API integration.
- Chatbot prompts and response handling.
- Booking information processing support.
- Fallback and error-handling mechanisms.
- Generative AI documentation.

### 🔗 API & Integration
- FastAPI implementation for Intent Classification.
- API documentation using Swagger / OpenAPI.
- Integration support for the main application backend.
- API and model testing documentation.

*These deliverables represent the planned development outputs and will be updated as implementation progresses.*

## 📁 Repository Structure

The repository is organized to support the development of Intent Classification and Generative AI components.

The directory structure and implementation details will be documented as development progresses.

## 🚀 Getting Started

Installation instructions, environment configuration, dependencies, and execution steps will be provided based on the final implementation.

API usage examples and model execution instructions will also be included to support integration and testing.

## 👥 Development Context

This repository is part of the Clover Vet Capstone Project — A26-CS123.

The AI Engineering learning path collaborates with:

- **Data Science Specialist (DS):** Provides prepared datasets, data documentation, and analytical support.
- **AI-Fullstack Developer (FS):** Integrates AI components with the application backend and frontend.

The AI Engineering team is responsible for developing and evaluating the AI components and supporting their integration into the overall Clover Vet application.

## 📌 Project Information

| Category | Details |
|---|---|
| **Project** | Clover Vet Capstone |
| **Project Code** | A26-CS123 |
| **Business Partner** | Clover Vet Pamulang |
| **Learning Path** | Gen-AI Engineer / AI Engineering |
| **Main Focus** | Intent Classification & Generative AI |
| **Parent Repository** | Clover Vet Capstone Main Repository |

---

<p align="center">
  🤖 <b>Clover Vet — AI Engineering</b><br>
  <i>Understanding customer intent, enabling smarter conversations.</i>
</p>
