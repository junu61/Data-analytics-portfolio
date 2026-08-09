# System Development Group Project 2025

Welcome to **System Development Group Project 2025**! This repository contains the code and trained model files for our desktop application.

## 📂 Project Structure

- **`Feeding_Dashboard.py`** – The main desktop application script.
- **`random_forest_pipeline.pkl`** – The trained machine learning model.
- **`Model_training/`** – Contains Jupyter Notebook files used for model processing and training.
- **📄 [Individual Reflection Report](Reports/Individual_Reflection_Report.pdf)** 
** – My individual contribution and reflection report.

---

## 👥 Team Members & Task Allocation

| Task | Team Members | Duration | Status |
|------|--------------|----------|--------|
| Writing the introduction, Aims, and objectives | **Junu** & Jatin | 3 weeks | ✅ Completed on time |
| Project Requirements | **Junu** | 3 weeks | ✅ Completed on time |
| Literature Review | Afia & **Junu** | 4 weeks | ⚠️ Required slight extension |
| Dashboard UI Design | Ada & Jatin | 4 weeks | ⚠️ Took longer than expected |
| Machine Learning Algorithm Analysis | Afia & Harminder Singh | 3 weeks | ⚠️ Slightly extended |
| Writing Dashboard Design and Testing (use case, class diagram, algorithm structure, sequence diagrams) with Sustainability | **Junu** & Harminder Singh | 2 weeks | ✅ Completed on time |
| GUI Implementation & Algorithm Implementation | Harminder Singh & Ada | 2 weeks | ⚠️ Slightly extended |
| Project Planning and Team Role Assignment with Risk Management | **Junu** | 1 week | ✅ Completed on time |
| Evaluation and Lessons Learned | **Junu** & Afia | 2 weeks | ✅ Completed on time |
| Testing the Application (before and after implementations) | Ada & **Junu** | 1 week | ✅ Completed on time |
| Proofreading Report | Ada & Harminder Singh | 1 week | ✅ Completed on time |
| Final Proofreading of the Report and video editing | Afia, **Junu** & Harminder Singh | 1 week | ✅ Completed before submission |

---

## 👤 My Contributions

As a key member of the development team, I contributed to:

### 📝 Documentation & Planning
- Wrote introduction, aims, and objectives
- Defined project requirements
- Created project planning and team role assignment with risk management
- Led evaluation and lessons learned section
- Final proofreading and video editing

### 📊 Design & Testing
- Created UML diagrams (use case, class diagrams, sequence diagrams)
- Designed dashboard structure with sustainability considerations
- Performed application testing (before and after implementations)
- Contributed to dashboard UI design decisions

### 🔬 Research
- Conducted literature review
- Analyzed machine learning algorithms

### 📄 Report Writing
- Primary report writer
- Coordinated with team members to align the report with collective vision
- Proofread and edited final report

For a detailed reflection on my contributions, challenges, and learnings, see:  
📄 **[Group Reflection Report](/Reports/Group_Report_Feeding_Dashboard.pdf)**

## Getting Started

### Prerequisites
Ensure you have Python installed along with the required dependencies. You may install them using:

```bash
pip install -r requirements.txt
```

### Required Imports
Ensure the following libraries are available in your environment:

```python
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import joblib
import os
from tkinter import ttk
from sklearn.base import BaseEstimator, TransformerMixin
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import io
```

### Running the Application
1. Place the `random_forest_pipeline.pkl` file in the same directory as `Feeding_Dashboard.py`.
2. Run the application using:

```bash
python Feeding_Dashboard.py
```

## Important Notes
- The **model file** (`random_forest_pipeline.pkl`) **must be in the same folder** as `Feeding_Dashboard.py` for the application to work correctly.
- The **Model_training folder** contains Jupyter Notebook files detailing the model training process.

-------

