# AI WhatsApp Fitness Coach (Healthify)

![Python](https://img.shields.io/badge/Python-3.10-blue)
![FastAPI](https://img.shields.io/badge/API-FastAPI-green)
![LLM](https://img.shields.io/badge/LLM-LLaMA-orange)
![Platform](https://img.shields.io/badge/Platform-WhatsApp-purple)


Healthify is an **AI-powered WhatsApp fitness and nutrition assistant** designed to provide personalized health guidance tailored to Nigerian lifestyles.

---

## Demo

Example WhatsApp interaction with the Healthify assistant.

![Chat Example 1](screenshots/chat_example1.png)

![Chat Example 2](screenshots/chat_example2.png)

---

## Table of Contents

- [Demo](#demo)
- [Project Overview](#project-overview)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [How the System Works](#how-the-system-works)
- [Setup](#setup)
- [Environment Variables](#environment-variables)
- [Running the Server](#running-the-server)
- [Example Conversation Flow](#example-conversation-flow)
- [Example Chat Screenshots](#example-chat-screenshots)
- [Limitations](#limitations)
- [Potential Applications](#potential-applications)
- [Technologies Used](#technologies-used)
- [Author](#author)

---


The system allows users to interact through WhatsApp and receive guidance on:

- Weight loss
- Weight gain
- Home workouts
- Nigerian meal planning

For longer structured outputs such as meal plans, the system automatically delivers the results via **email** to ensure messages are not truncated in the chat interface.

This project explores how conversational AI agents can be combined with messaging platforms to create practical and accessible health guidance tools.

---

# Project Overview

Healthify operates as a conversational AI agent connected to **WhatsApp using the Twilio API**.

Users interact with the assistant through natural language messages. The system then:

- Collects relevant information about the user (goal, lifestyle, diet)
- Uses a Large Language Model to generate personalized guidance
- Sends short responses through WhatsApp
- Sends longer structured outputs (such as meal plans) through email

This architecture allows the system to balance **concise messaging with detailed guidance**.

---

# Key Features

## Conversational AI Assistant
Users interact with the system using natural language via WhatsApp.

## Fitness Guidance
Provides beginner-friendly exercise recommendations that can be performed at home.

## Nigerian Meal Planning
Generates meal plans using foods commonly available in Nigeria.

## Email Delivery for Long Responses
Structured meal plans are automatically sent via email to avoid message truncation in chat platforms.

## Conversation State Management
The system tracks conversation stages to guide users through structured information gathering.

## Session Reset
Users can reset their session using a command to start a new conversation.

---

# System Architecture

The project uses a lightweight API architecture.

WhatsApp messages are received through **Twilio webhooks**, processed by a **FastAPI server**, and passed to the **LLM agent** for response generation.

System flow:

```
User (WhatsApp)

↓
Twilio WhatsApp API
↓
FastAPI Webhook Server
↓
Agent Logic (Conversation Stages)
↓
LLM Response Generation

→ WhatsApp Response
→ Email Delivery (for meal plans)
```

This design ensures conversational responses remain short while detailed outputs can still be delivered when necessary.

---

# Project Structure

```
healthify-ai-fitness-coach/

├── agent/
│   ├── agent_core.py
│   ├── system_prompt.py
│   └── email_prompt.py
│
├── storage/
│   └── database.py
│
├── utils/
│   └── email_sender.py
│
├── llm_client.py
├── app.py
│
├── .env
├── requirements.txt
└── README.md
```

### agent/
Contains the conversational agent logic, prompts, and conversation flow management.

### storage/
Handles user session storage and conversation state using SQLite.

### utils/
Utility functions including the email sending module.

### app.py
The FastAPI server that receives and processes Twilio webhook requests.

---

# How the System Works

The assistant follows a structured conversation flow.

1. The user sends a message through WhatsApp  
2. The system determines the user's goal  
3. Additional information such as lifestyle and diet is collected  
4. The LLM generates personalized advice  

Short responses are delivered directly through WhatsApp.

When a detailed meal plan is requested, the system:

1. Generates the full plan using the LLM  
2. Sends the result via email  
3. Notifies the user in WhatsApp that the plan has been delivered  

---

# Setup

## 1. Clone the repository

```
git clone https://github.com/yourusername/healthify-ai-fitness-coach
```

## 2. Navigate into the project

```
cd healthify-ai-fitness-coach
```

## 3. Install dependencies

```
pip install -r requirements.txt
```

---

# Environment Variables

Create a `.env` file in the root directory.

Example configuration:

```
TWILIO_ACCOUNT_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886

GROQ_API_KEY=your_api_key

EMAIL_ADDRESS=your_email
EMAIL_PASSWORD=your_app_password
```

---

# Running the Server

Start the API server:

```
uvicorn app:app --reload
```

The server will run locally on:

```
http://127.0.0.1:8000
```

---

# Example Conversation Flow

Example interaction:

**User**

```
I want to lose weight
```

**Assistant**

```
Are you mostly active during the day or more sedentary?
```

**User**

```
Sedentary
```

**Assistant**

```
What does your typical diet look like?
```

After collecting information, the system generates a personalized meal plan and sends it via email.

---

# Example Chat Screenshots

Below are example screenshots of the WhatsApp interaction with the AI assistant.

These screenshots demonstrate the conversational flow between the user and the Healthify assistant.

![Chat Example 1](screenshots/chat_example1.png)

![Chat Example 2](screenshots/chat_example2.png)

The assistant collects information step-by-step and then generates personalized fitness or nutrition guidance based on the user's responses.

---

# Limitations

Healthify relies on **large language models**, which are probabilistic systems. While the prompts guide the model toward consistent outputs, minor formatting inconsistencies may occasionally occur in longer generated responses such as meal plans.

Additionally, this project currently runs on the **Twilio WhatsApp Sandbox environment**. The sandbox version has messaging limitations, and because this project uses the **free Twilio tier**, responses must remain relatively short to avoid truncation.

To work around this limitation, the system sends **long-form responses such as detailed meal plans via email instead of WhatsApp**.

In a production deployment using the **Twilio WhatsApp Business API**, longer and richer responses could be delivered directly within the chat interface.

---

# Potential Applications

Systems like Healthify could be used in:

- WhatsApp health assistants
- Digital wellness platforms
- AI nutrition coaching tools
- Preventive health guidance systems

The goal is to make **health guidance more accessible through everyday messaging platforms**.

---

# Technologies Used

- Python
- FastAPI
- Twilio WhatsApp API
- Large Language Models (LLaMA via Groq)
- SQLite
- SMTP Email Integration

---

# Author

**Benny Adenugba-Omonubi**  
AI / Machine Learning Developer

This project was developed as part of my exploration into building **AI-powered conversational agents that integrate large language models with real-world messaging platforms**.

With a background in **Physiology**, I am particularly interested in how AI systems can support health, wellness, and human-centered applications, while continuing to explore broader machine learning and AI engineering problems.