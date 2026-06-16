# AI-Based Speech Therapy Assistant

## Overview

An AI-powered speech therapy application designed to assist users in improving pronunciation through automatic speech recognition, pronunciation assessment, phoneme-level feedback, and progress tracking.

## Features

- Automatic Speech Recognition using OpenAI Whisper
- Pronunciation assessment using Levenshtein Distance
- Personalized pronunciation feedback
- Phoneme-level error detection using the CMU Pronouncing Dictionary
- SQLite-based progress tracking
- Practice history dashboard
- Flask-based web interface

## Technologies Used

- Python
- Flask
- OpenAI Whisper
- SQLite
- NLTK
- CMU Pronouncing Dictionary
- HTML
- FFmpeg

## System Architecture

User
↓
Flask Web Application
↓
Whisper ASR
↓
Pronunciation Assessment
↓
Phoneme Analysis
↓
Feedback Generation
↓
SQLite Database
↓
History Dashboard

## Installation

1. Clone the repository.
2. Create a virtual environment.
3. Install dependencies.

pip install -r requirements.txt

4. Install FFmpeg.
5. Run:

python flask_app.py

## Future Work

- Real-time microphone recording
- Forced alignment for improved phoneme analysis
- Support for multilingual speech therapy
- Clinical validation with speech pathology datasets

