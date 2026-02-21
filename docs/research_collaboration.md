# Research Collaboration Guide for InventoryBot

## Overview

This document outlines research collaboration opportunities for the InventoryBot project, specifically targeting partnerships with IISc Bangalore and participation in programs like ARTPARK.

## Research Problems Worth Pursuing

### 1. Dynamic SLAM in Warehouse Environments

**Problem Statement:**
Traditional SLAM algorithms assume a static environment. Warehouses are highly dynamic - items move, workers walk around, and shelf contents change daily. How can we build maps that adapt to these changes?

**Research Questions:**
- How to distinguish between permanent structures and temporary objects?
- Can we predict which areas are likely to change?
- How to efficiently update maps without full re-mapping?

**Potential Contributions:**
- Novel SLAM algorithm for semi-static environments
- Benchmark dataset for dynamic warehouse SLAM
- Real-time map update strategies

**IISc Contact:** RBCCPS faculty working on mobile robotics

---

### 2. Vision-Language Models for Inventory Understanding

**Problem Statement:**
Current inventory systems rely on barcodes/RFID. Can we use VLMs to understand inventory without explicit tags? "What products are on this shelf?" "Is anything misplaced?"

**Research Questions:**
- How to fine-tune VLMs for warehouse-specific vocabulary?
- Can VLMs reliably count items in cluttered scenes?
- How to handle products the model hasn't seen before?

**Potential Contributions:**
- Warehouse-specific VLM fine-tuning methodology
- Zero-shot inventory recognition benchmark
- Hybrid barcode + vision system

**IISc Contact:** CDS (Computational and Data Sciences) faculty

---

### 3. Optimal Coverage Path Planning

**Problem Statement:**
Given a warehouse layout, what's the most efficient path to scan all inventory? Consider battery constraints, priority zones, and time windows.

**Research Questions:**
- How to balance coverage completeness vs. time efficiency?
- Can we learn optimal paths from historical data?
- How to handle dynamic obstacles (workers, forklifts)?

**Potential Contributions:**
- Novel coverage planning algorithm for structured environments
- Learning-based path optimization
- Multi-robot coordination strategies

**IISc Contact:** Aerospace Engineering (Debasish Ghose - multi-robot systems)

---

### 4. Anomaly Detection in Inventory

**Problem Statement:**
Detect when something is wrong: misplaced items, damaged products, incorrect quantities, expired goods.

**Research Questions:**
- How to define "normal" for diverse inventory?
- Can we detect anomalies with limited training data?
- How to explain anomalies to warehouse operators?

**Potential Contributions:**
- Few-shot anomaly detection for inventory
- Explainable AI for warehouse anomalies
- Real-time anomaly alerting system

---

### 5. Sim-to-Real Transfer for Warehouse Robots

**Problem Statement:**
Training robots in simulation is cheap and safe. But simulated warehouses don't perfectly match reality. How do we bridge this gap?

**Research Questions:**
- What aspects of warehouses are hardest to simulate?
- Can domain randomization help?
- How much real-world data is needed for fine-tuning?

**Potential Contributions:**
- Warehouse simulation benchmark
- Domain adaptation techniques for inventory robots
- Minimal real-world data requirements study

---

## How to Approach IISc for Collaboration

### Step 1: Prepare Your Materials

Before reaching out, have ready:
1. **Working prototype** (even simulation-based)
2. **Clear problem statement** (1-2 pages)
3. **Preliminary results** (if any)
4. **Your background** (resume/portfolio)

### Step 2: Identify the Right Faculty

| Research Area | Faculty | Department |
|---------------|---------|------------|
| Mobile Robotics | Shishir Kolathaya | RBCCPS |
| Multi-Robot Systems | Debasish Ghose | Aerospace |
| Safe Autonomy | Pushpak Jagtap | RBCCPS |
| Machine Learning | Multiple | CDS |

### Step 3: Draft Your Email

```
Subject: Research Collaboration Proposal - Autonomous Inventory Scanning Robot

Dear Prof. [Name],

I am [Your Name], working on an autonomous inventory scanning robot 
for warehouse automation. I came across your work on [specific paper/project] 
and believe there's potential for collaboration.

[Brief description of your project - 2-3 sentences]

I've identified [specific research problem] as an area where your expertise 
in [their specialty] could be valuable. I have a working prototype that 
demonstrates [what it does].

I would appreciate the opportunity to discuss potential collaboration, 
whether through:
- Joint research project
- ARTPARK incubation program
- Student project supervision

I've attached a brief proposal document. Would you be available for a 
15-minute call to discuss?

Best regards,
[Your Name]
[Your Contact]
[Link to demo/GitHub]
```

### Step 4: Apply to ARTPARK

**Spark Program** (4-5 months, early stage):
- Apply at: artpark.in
- Requirements: Clear problem statement, basic prototype
- Benefits: Mentorship, workspace, small funding

**Ignite Program** (substantial funding up to ₹2 Cr):
- Requirements: Working prototype, market validation
- Benefits: Full incubation, manufacturing support

---

## Publication Venues

### Conferences
- **ICRA** (IEEE International Conference on Robotics and Automation)
- **IROS** (IEEE/RSJ International Conference on Intelligent Robots and Systems)
- **CoRL** (Conference on Robot Learning)
- **RSS** (Robotics: Science and Systems)

### Journals
- **IEEE Transactions on Robotics**
- **Autonomous Robots**
- **Journal of Field Robotics**

### Indian Venues
- **ICVGIP** (Indian Conference on Computer Vision, Graphics and Image Processing)
- **AIR** (Advances in Robotics - ACM India)

---

## Funding Opportunities

| Program | Amount | Focus |
|---------|--------|-------|
| ARTPARK Ignite | Up to ₹2 Cr | AI/Robotics startups |
| DST SERB | Varies | Research projects |
| BIRAC BIG | Up to ₹50 L | Biotech/Healthcare |
| Startup India | Various | General startups |
| MEITY | Varies | Electronics/IT |

---

## Timeline for Research Collaboration

```
Month 1-2: Preparation
├── Complete working prototype
├── Document technical approach
├── Identify target faculty
└── Draft collaboration proposal

Month 3: Outreach
├── Send emails to faculty
├── Apply to ARTPARK Spark
├── Attend IISc open days/seminars
└── Network at robotics meetups

Month 4-6: Collaboration Setup
├── Formalize collaboration agreement
├── Define research objectives
├── Set up regular meetings
└── Begin joint development

Month 7-12: Research & Publication
├── Conduct experiments
├── Collect data
├── Write paper
└── Submit to conference/journal
```

---

## Resources

### IISc Links
- RBCCPS: https://cps.iisc.ac.in
- ARTPARK: https://artpark.in
- Robotics Lab: https://iisc-robotics.github.io

### Learning Resources
- ROS2 Tutorials: https://docs.ros.org
- OpenCV: https://opencv.org
- PyTorch: https://pytorch.org

### Datasets
- Open Images: https://storage.googleapis.com/openimages
- COCO: https://cocodataset.org
- Warehouse datasets: Search on Kaggle, Papers with Code
