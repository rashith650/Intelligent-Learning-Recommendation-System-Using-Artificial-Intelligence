"""
Seed data for EduPulse AI — Intelligent Learning Recommendation System.
Contains curated courses across 6 CS/Engineering domains, skill taxonomy,
career tracks, diagnostic quiz bank, and deterministic synthetic learners
so collaborative filtering, clustering, and offline evaluation metrics
operate on realistic interaction data out of the box.
"""

import random

DOMAINS = [
    "Artificial Intelligence & ML",
    "Data Science & Analytics",
    "Web & Full-Stack Dev",
    "Cloud & DevOps",
    "Cybersecurity",
    "Algorithms & Core CS",
]

LEARNING_STYLES = ["Visual", "Hands-On", "Reading", "Mixed"]
DIFFICULTY_LEVELS = ["Beginner", "Intermediate", "Advanced"]
DIFFICULTY_SCORE = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}

CAREER_TRACKS = [
    {
        "id": "ml_engineer",
        "title": "Machine Learning Engineer",
        "domain": "Artificial Intelligence & ML",
        "description": "Design, train, evaluate, and deploy production ML and deep learning models.",
        "target_skills": [
            "Python", "Linear Algebra", "Statistics", "Machine Learning",
            "Deep Learning", "NLP", "MLOps", "Model Evaluation"
        ],
        "recommended_sequence": [
            "CRS-101", "CRS-201", "CRS-601", "CRS-102", "CRS-103", "CRS-104", "CRS-105", "CRS-107"
        ],
    },
    {
        "id": "data_analyst",
        "title": "Data Scientist & Analyst",
        "domain": "Data Science & Analytics",
        "description": "Turn raw datasets into actionable business insights, dashboards, and forecasts.",
        "target_skills": [
            "Python", "SQL", "Statistics", "Data Visualization",
            "Exploratory Analysis", "Feature Engineering", "Time Series", "Machine Learning"
        ],
        "recommended_sequence": [
            "CRS-201", "CRS-202", "CRS-203", "CRS-204", "CRS-205", "CRS-102", "CRS-206", "CRS-207"
        ],
    },
    {
        "id": "fullstack_dev",
        "title": "Full-Stack Web Developer",
        "domain": "Web & Full-Stack Dev",
        "description": "Build scalable web apps from responsive UIs to APIs, databases, and auth.",
        "target_skills": [
            "HTML/CSS", "JavaScript", "React", "REST APIs",
            "SQL", "Node.js", "System Design", "Testing"
        ],
        "recommended_sequence": [
            "CRS-301", "CRS-302", "CRS-303", "CRS-304", "CRS-202", "CRS-305", "CRS-306", "CRS-307"
        ],
    },
    {
        "id": "cloud_devops",
        "title": "Cloud & DevOps Engineer",
        "domain": "Cloud & DevOps",
        "description": "Automate CI/CD, container orchestration, infrastructure as code, and SRE.",
        "target_skills": [
            "Linux", "Networking", "Docker", "Kubernetes",
            "CI/CD", "Cloud Architecture", "Monitoring", "Security Basics"
        ],
        "recommended_sequence": [
            "CRS-401", "CRS-402", "CRS-403", "CRS-404", "CRS-405", "CRS-406", "CRS-407"
        ],
    },
    {
        "id": "cyber_analyst",
        "title": "Cybersecurity Analyst",
        "domain": "Cybersecurity",
        "description": "Defend networks, audit web apps, detect threats, and respond to incidents.",
        "target_skills": [
            "Networking", "Linux", "Security Basics", "Cryptography",
            "Web Security", "Ethical Hacking", "Incident Response", "Threat Detection"
        ],
        "recommended_sequence": [
            "CRS-501", "CRS-401", "CRS-502", "CRS-503", "CRS-504", "CRS-505", "CRS-506"
        ],
    },
]

# 42 rich, realistic courses across 6 domains
COURSES = [
    # --- Artificial Intelligence & ML (8) ---
    {
        "id": "CRS-101",
        "title": "Python & Math Foundations for AI",
        "domain": "Artificial Intelligence & ML",
        "difficulty": "Beginner",
        "format": "Hands-On",
        "duration_hours": 14,
        "rating": 4.8,
        "provider": "EduPulse Core",
        "skills": ["Python", "Linear Algebra", "Statistics", "NumPy"],
        "prerequisites": [],
        "tags": ["python", "vectors", "matrices", "probability", "ai foundations", "numpy"],
        "description": "Master Python programming alongside essential linear algebra, calculus intuition, and probability required for machine learning.",
        "modules": ["Python Data Structures", "Vectors & Matrix Operations", "Probability Distributions", "Mini-Project: Statistical Explorer"],
    },
    {
        "id": "CRS-102",
        "title": "Supervised & Unsupervised Machine Learning",
        "domain": "Artificial Intelligence & ML",
        "difficulty": "Intermediate",
        "format": "Hands-On",
        "duration_hours": 22,
        "rating": 4.9,
        "provider": "EduPulse AI Lab",
        "skills": ["Machine Learning", "Model Evaluation", "Feature Engineering", "Scikit-Learn"],
        "prerequisites": ["CRS-101"],
        "tags": ["regression", "classification", "clustering", "knn", "svm", "random forest", "kmeans", "scikit-learn"],
        "description": "Implement end-to-end regression, classification, decision trees, ensembles, and K-Means clustering with proper cross-validation.",
        "modules": ["Linear & Logistic Regression", "Trees & Random Forests", "Clustering & PCA", "Model Evaluation & Tuning"],
    },
    {
        "id": "CRS-103",
        "title": "Deep Learning & Neural Networks",
        "domain": "Artificial Intelligence & ML",
        "difficulty": "Intermediate",
        "format": "Visual",
        "duration_hours": 24,
        "rating": 4.8,
        "provider": "EduPulse AI Lab",
        "skills": ["Deep Learning", "PyTorch", "Backpropagation", "CNNs"],
        "prerequisites": ["CRS-102"],
        "tags": ["neural networks", "backpropagation", "cnn", "pytorch", "gradient descent", "activation functions"],
        "description": "Build intuition through visual animations and implement multi-layer perceptrons, CNNs, and sequence models from scratch and in PyTorch.",
        "modules": ["Perceptrons & Backprop", "Regularization & Optimization", "Convolutional Networks", "Training Diagnostics"],
    },
    {
        "id": "CRS-104",
        "title": "Natural Language Processing & Transformers",
        "domain": "Artificial Intelligence & ML",
        "difficulty": "Advanced",
        "format": "Hands-On",
        "duration_hours": 20,
        "rating": 4.9,
        "provider": "EduPulse Research",
        "skills": ["NLP", "Transformers", "Deep Learning", "Text Mining"],
        "prerequisites": ["CRS-102", "CRS-103"],
        "tags": ["nlp", "tfidf", "word embeddings", "attention", "bert", "transformers", "sentiment", "llm"],
        "description": "Progress from TF-IDF and cosine similarity to embeddings, attention mechanisms, transformer fine-tuning, and retrieval-augmented QA.",
        "modules": ["Tokenization & TF-IDF", "Word Embeddings", "Self-Attention & Transformers", "RAG & Semantic Search"],
    },
    {
        "id": "CRS-105",
        "title": "Recommender Systems in Practice",
        "domain": "Artificial Intelligence & ML",
        "difficulty": "Intermediate",
        "format": "Hands-On",
        "duration_hours": 16,
        "rating": 4.9,
        "provider": "EduPulse Research",
        "skills": ["Recommender Systems", "Collaborative Filtering", "Machine Learning", "Model Evaluation"],
        "prerequisites": ["CRS-102"],
        "tags": ["recommendation", "collaborative filtering", "content-based", "matrix factorization", "hybrid", "ndcg", "cosine similarity"],
        "description": "Architect content-based, collaborative, matrix factorization, and hybrid recommendation engines evaluated with Precision@K and NDCG.",
        "modules": ["Content-Based TF-IDF", "User/Item Collaborative Filtering", "Hybrid Ranking & Cold Start", "Offline Evaluation Metrics"],
    },
    {
        "id": "CRS-106",
        "title": "Computer Vision & Object Detection",
        "domain": "Artificial Intelligence & ML",
        "difficulty": "Advanced",
        "format": "Visual",
        "duration_hours": 18,
        "rating": 4.7,
        "provider": "EduPulse AI Lab",
        "skills": ["Computer Vision", "CNNs", "Deep Learning", "OpenCV"],
        "prerequisites": ["CRS-103"],
        "tags": ["vision", "opencv", "object detection", "segmentation", "yolo", "image classification"],
        "description": "Process real-world imagery, build classification pipelines, and deploy real-time object detection and segmentation models.",
        "modules": ["Image Filters & OpenCV", "Transfer Learning", "Detection Architectures", "Deployment Optimization"],
    },
    {
        "id": "CRS-107",
        "title": "MLOps & Production Model Deployment",
        "domain": "Artificial Intelligence & ML",
        "difficulty": "Advanced",
        "format": "Mixed",
        "duration_hours": 15,
        "rating": 4.7,
        "provider": "CloudScale Academy",
        "skills": ["MLOps", "Docker", "REST APIs", "Model Evaluation"],
        "prerequisites": ["CRS-102"],
        "tags": ["mlops", "fastapi", "model registry", "drift", "monitoring", "ci/cd", "deployment"],
        "description": "Take notebooks to reliable APIs with experiment tracking, automated retraining pipelines, containerization, and drift monitoring.",
        "modules": ["Experiment Tracking", "Serving Models via APIs", "Data Drift Monitoring", "Automated Retraining Pipelines"],
    },
    {
        "id": "CRS-108",
        "title": "Explainable AI & Responsible ML",
        "domain": "Artificial Intelligence & ML",
        "difficulty": "Intermediate",
        "format": "Reading",
        "duration_hours": 10,
        "rating": 4.6,
        "provider": "EduPulse Ethics",
        "skills": ["Explainable AI", "Model Evaluation", "Statistics", "AI Ethics"],
        "prerequisites": ["CRS-102"],
        "tags": ["xai", "shap", "lime", "fairness", "bias", "interpretability", "ethics"],
        "description": "Interpret black-box predictions with SHAP, LIME, feature attributions, fairness audits, and transparent model documentation.",
        "modules": ["Interpretability Foundations", "SHAP & LIME Explanations", "Bias & Fairness Audits", "Transparent Model Cards"],
    },

    # --- Data Science & Analytics (7) ---
    {
        "id": "CRS-201",
        "title": "Data Analysis with Python & Pandas",
        "domain": "Data Science & Analytics",
        "difficulty": "Beginner",
        "format": "Hands-On",
        "duration_hours": 12,
        "rating": 4.8,
        "provider": "EduPulse Core",
        "skills": ["Python", "Exploratory Analysis", "Data Cleaning", "NumPy"],
        "prerequisites": [],
        "tags": ["pandas", "data cleaning", "eda", "csv", "groupby", "data wrangling"],
        "description": "Clean messy real-world datasets, handle missing values, reshape tables, and uncover trends using Pandas and NumPy.",
        "modules": ["Series & DataFrames", "Missing Data & Outliers", "GroupBy & Merging", "EDA Case Study"],
    },
    {
        "id": "CRS-202",
        "title": "SQL & Relational Database Mastery",
        "domain": "Data Science & Analytics",
        "difficulty": "Beginner",
        "format": "Hands-On",
        "duration_hours": 13,
        "rating": 4.8,
        "provider": "DataForge",
        "skills": ["SQL", "Database Design", "Exploratory Analysis"],
        "prerequisites": [],
        "tags": ["sql", "joins", "window functions", "sqlite", "postgres", "indexing", "normalization"],
        "description": "Write analytical SQL queries using joins, CTEs, window functions, and schema normalization for high-throughput apps.",
        "modules": ["Filtering & Joins", "Aggregations & Subqueries", "Window Functions & CTEs", "Indexing & Query Tuning"],
    },
    {
        "id": "CRS-203",
        "title": "Applied Statistics & Hypothesis Testing",
        "domain": "Data Science & Analytics",
        "difficulty": "Intermediate",
        "format": "Reading",
        "duration_hours": 14,
        "rating": 4.7,
        "provider": "EduPulse Core",
        "skills": ["Statistics", "Probability", "A/B Testing", "Model Evaluation"],
        "prerequisites": ["CRS-201"],
        "tags": ["statistics", "hypothesis", "p-value", "anova", "confidence interval", "ab testing", "bayesian"],
        "description": "Make rigorous data-driven decisions using distributions, confidence intervals, t-tests, chi-square tests, and Bayesian updating.",
        "modules": ["Descriptive & Inferential Stats", "Hypothesis Testing", "A/B Experiment Design", "Bayesian Thinking"],
    },
    {
        "id": "CRS-204",
        "title": "Data Storytelling & Visual Analytics",
        "domain": "Data Science & Analytics",
        "difficulty": "Beginner",
        "format": "Visual",
        "duration_hours": 10,
        "rating": 4.7,
        "provider": "InsightStudio",
        "skills": ["Data Visualization", "Exploratory Analysis", "Communication"],
        "prerequisites": ["CRS-201"],
        "tags": ["charts", "dashboards", "visualization", "storytelling", "matplotlib", "power bi", "tableau"],
        "description": "Design executive-ready charts and interactive dashboards that communicate insights clearly without visual clutter.",
        "modules": ["Choosing the Right Chart", "Color & Visual Hierarchy", "Interactive Dashboards", "Executive Storytelling"],
    },
    {
        "id": "CRS-205",
        "title": "Feature Engineering & Data Pipelines",
        "domain": "Data Science & Analytics",
        "difficulty": "Intermediate",
        "format": "Hands-On",
        "duration_hours": 12,
        "rating": 4.6,
        "provider": "DataForge",
        "skills": ["Feature Engineering", "Python", "SQL", "Exploratory Analysis"],
        "prerequisites": ["CRS-201", "CRS-202"],
        "tags": ["features", "scaling", "encoding", "etl", "pipelines", "imputation"],
        "description": "Transform raw transactional logs into predictive features using scaling, encoding, leakage prevention, and reproducible ETL.",
        "modules": ["Encoding Categorical Data", "Scaling & Transformations", "Preventing Data Leakage", "Automated ETL Pipelines"],
    },
    {
        "id": "CRS-206",
        "title": "Time Series Forecasting & Anomaly Detection",
        "domain": "Data Science & Analytics",
        "difficulty": "Advanced",
        "format": "Mixed",
        "duration_hours": 16,
        "rating": 4.7,
        "provider": "EduPulse Research",
        "skills": ["Time Series", "Statistics", "Machine Learning", "Python"],
        "prerequisites": ["CRS-203", "CRS-102"],
        "tags": ["time series", "arima", "forecasting", "seasonality", "anomaly", "prophet"],
        "description": "Model trends, seasonality, and autocorrelation using ARIMA, exponential smoothing, and ML-based forecasting workflows.",
        "modules": ["Decomposition & Stationarity", "ARIMA & SARIMA", "ML Forecasting Features", "Anomaly Detection"],
    },
    {
        "id": "CRS-207",
        "title": "Big Data Processing with Spark",
        "domain": "Data Science & Analytics",
        "difficulty": "Advanced",
        "format": "Hands-On",
        "duration_hours": 17,
        "rating": 4.5,
        "provider": "CloudScale Academy",
        "skills": ["Big Data", "Python", "SQL", "Cloud Architecture"],
        "prerequisites": ["CRS-202", "CRS-205"],
        "tags": ["spark", "pyspark", "distributed", "etl", "parquet", "big data"],
        "description": "Scale analytical workloads across distributed clusters using PySpark DataFrames, partitioning, and columnar storage.",
        "modules": ["Distributed Concepts", "PySpark DataFrames", "Partitioning & Shuffles", "Performance Optimization"],
    },

    # --- Web & Full-Stack Dev (7) ---
    {
        "id": "CRS-301",
        "title": "Modern HTML, CSS & Responsive Design",
        "domain": "Web & Full-Stack Dev",
        "difficulty": "Beginner",
        "format": "Visual",
        "duration_hours": 10,
        "rating": 4.8,
        "provider": "WebCraft Studio",
        "skills": ["HTML/CSS", "Responsive UI", "Accessibility"],
        "prerequisites": [],
        "tags": ["html", "css", "flexbox", "grid", "responsive", "accessibility", "ui"],
        "description": "Craft semantic, accessible, mobile-first web layouts using Flexbox, CSS Grid, custom properties, and clean typography.",
        "modules": ["Semantic HTML5", "Flexbox & Grid Systems", "Design Tokens & Themes", "WCAG Accessibility Basics"],
    },
    {
        "id": "CRS-302",
        "title": "JavaScript ES6+ & Asynchronous Programming",
        "domain": "Web & Full-Stack Dev",
        "difficulty": "Beginner",
        "format": "Hands-On",
        "duration_hours": 15,
        "rating": 4.8,
        "provider": "WebCraft Studio",
        "skills": ["JavaScript", "DOM", "Async Programming"],
        "prerequisites": ["CRS-301"],
        "tags": ["javascript", "es6", "promises", "async", "await", "dom", "fetch", "closures"],
        "description": "Master modern JavaScript fundamentals including closures, modules, DOM manipulation, Promises, async/await, and Fetch API.",
        "modules": ["Scope & Closures", "Modern Array/Object Patterns", "Async/Await & Fetch", "Client-Side State"],
    },
    {
        "id": "CRS-303",
        "title": "Frontend Engineering with React",
        "domain": "Web & Full-Stack Dev",
        "difficulty": "Intermediate",
        "format": "Hands-On",
        "duration_hours": 20,
        "rating": 4.9,
        "provider": "WebCraft Studio",
        "skills": ["React", "JavaScript", "State Management", "Testing"],
        "prerequisites": ["CRS-302"],
        "tags": ["react", "hooks", "components", "spa", "routing", "state", "frontend"],
        "description": "Build component-driven single-page applications with hooks, state patterns, routing, form handling, and performance tuning.",
        "modules": ["Components & Props", "Hooks & Context", "Routing & Data Fetching", "Testing & Performance"],
    },
    {
        "id": "CRS-304",
        "title": "Backend APIs with Node.js & Python",
        "domain": "Web & Full-Stack Dev",
        "difficulty": "Intermediate",
        "format": "Hands-On",
        "duration_hours": 18,
        "rating": 4.8,
        "provider": "StackFoundry",
        "skills": ["REST APIs", "Node.js", "Python", "Authentication"],
        "prerequisites": ["CRS-302"],
        "tags": ["api", "rest", "node", "express", "flask", "fastapi", "jwt", "backend"],
        "description": "Design clean RESTful APIs with validation, authentication, error handling, pagination, and secure middleware patterns.",
        "modules": ["REST Design Principles", "Middleware & Routing", "JWT & Session Auth", "Error Handling & Logging"],
    },
    {
        "id": "CRS-305",
        "title": "Full-Stack Authentication & App Security",
        "domain": "Web & Full-Stack Dev",
        "difficulty": "Intermediate",
        "format": "Mixed",
        "duration_hours": 12,
        "rating": 4.7,
        "provider": "ShieldWeb",
        "skills": ["Authentication", "Web Security", "REST APIs", "Security Basics"],
        "prerequisites": ["CRS-304"],
        "tags": ["oauth", "jwt", "rbac", "csrf", "xss", "hashing", "cookies"],
        "description": "Protect user accounts and APIs with salted password hashing, OAuth2 flows, role-based access control, and OWASP defenses.",
        "modules": ["Password Hashing & Sessions", "OAuth2 & OIDC Flows", "Role-Based Access Control", "XSS/CSRF Mitigation"],
    },
    {
        "id": "CRS-306",
        "title": "Automated Testing & Quality Engineering",
        "domain": "Web & Full-Stack Dev",
        "difficulty": "Intermediate",
        "format": "Reading",
        "duration_hours": 11,
        "rating": 4.6,
        "provider": "StackFoundry",
        "skills": ["Testing", "CI/CD", "JavaScript", "REST APIs"],
        "prerequisites": ["CRS-303", "CRS-304"],
        "tags": ["testing", "unit test", "integration", "pytest", "jest", "playwright", "tdd"],
        "description": "Write maintainable unit, integration, and end-to-end test suites that catch regressions early in CI pipelines.",
        "modules": ["Test Pyramid Strategy", "Unit Testing Patterns", "API Integration Tests", "E2E Browser Automation"],
    },
    {
        "id": "CRS-307",
        "title": "Scalable Web System Design",
        "domain": "Web & Full-Stack Dev",
        "difficulty": "Advanced",
        "format": "Visual",
        "duration_hours": 16,
        "rating": 4.9,
        "provider": "ArchLab",
        "skills": ["System Design", "Cloud Architecture", "Database Design", "Caching"],
        "prerequisites": ["CRS-304", "CRS-202"],
        "tags": ["system design", "caching", "redis", "load balancing", "queues", "microservices", "scaling"],
        "description": "Architect high-availability web platforms using caching, queues, load balancers, database sharding, and CDN strategies.",
        "modules": ["Horizontal Scaling & LB", "Caching Strategies", "Async Message Queues", "Case Studies & Trade-offs"],
    },

    # --- Cloud & DevOps (7) ---
    {
        "id": "CRS-401",
        "title": "Linux Administration & Shell Scripting",
        "domain": "Cloud & DevOps",
        "difficulty": "Beginner",
        "format": "Hands-On",
        "duration_hours": 12,
        "rating": 4.7,
        "provider": "CloudScale Academy",
        "skills": ["Linux", "Shell Scripting", "Security Basics"],
        "prerequisites": [],
        "tags": ["linux", "bash", "cli", "permissions", "systemd", "ssh", "processes"],
        "description": "Navigate servers confidently, manage users and services, automate workflows with Bash, and troubleshoot logs.",
        "modules": ["Filesystem & Permissions", "Process & Service Control", "Bash Automation", "SSH & Log Analysis"],
    },
    {
        "id": "CRS-402",
        "title": "Computer Networking Essentials",
        "domain": "Cloud & DevOps",
        "difficulty": "Beginner",
        "format": "Visual",
        "duration_hours": 14,
        "rating": 4.8,
        "provider": "NetCore Lab",
        "skills": ["Networking", "Security Basics", "Cloud Architecture"],
        "prerequisites": [],
        "tags": ["tcp/ip", "http", "dns", "tls", "subnetting", "firewalls", "networking"],
        "description": "Visualize packets across the OSI model, DNS resolution, TCP handshakes, TLS encryption, subnets, and reverse proxies.",
        "modules": ["OSI & TCP/IP Layers", "IP Addressing & Subnets", "DNS, HTTP & TLS", "Routing & Firewalls"],
    },
    {
        "id": "CRS-403",
        "title": "Docker & Container Fundamentals",
        "domain": "Cloud & DevOps",
        "difficulty": "Intermediate",
        "format": "Hands-On",
        "duration_hours": 11,
        "rating": 4.8,
        "provider": "CloudScale Academy",
        "skills": ["Docker", "Linux", "CI/CD"],
        "prerequisites": ["CRS-401"],
        "tags": ["docker", "containers", "dockerfile", "compose", "images", "volumes"],
        "description": "Package reproducible multi-service applications using slim Dockerfiles, multi-stage builds, volumes, and Docker Compose.",
        "modules": ["Images & Containers", "Multi-Stage Dockerfiles", "Networking & Volumes", "Docker Compose Stacks"],
    },
    {
        "id": "CRS-404",
        "title": "Kubernetes Orchestration in Action",
        "domain": "Cloud & DevOps",
        "difficulty": "Advanced",
        "format": "Hands-On",
        "duration_hours": 19,
        "rating": 4.7,
        "provider": "CloudScale Academy",
        "skills": ["Kubernetes", "Docker", "Cloud Architecture", "Monitoring"],
        "prerequisites": ["CRS-402", "CRS-403"],
        "tags": ["kubernetes", "k8s", "pods", "deployments", "helm", "ingress", "autoscaling"],
        "description": "Deploy resilient containerized workloads with Deployments, Services, Ingress, ConfigMaps, autoscaling, and Helm charts.",
        "modules": ["Pods & Deployments", "Services & Ingress", "Config, Secrets & Probes", "Autoscaling & Helm"],
    },
    {
        "id": "CRS-405",
        "title": "CI/CD Pipelines & GitOps Automation",
        "domain": "Cloud & DevOps",
        "difficulty": "Intermediate",
        "format": "Hands-On",
        "duration_hours": 12,
        "rating": 4.7,
        "provider": "StackFoundry",
        "skills": ["CI/CD", "Testing", "Docker", "Git"],
        "prerequisites": ["CRS-403"],
        "tags": ["cicd", "github actions", "gitops", "automation", "pipelines", "release"],
        "description": "Automate linting, testing, security scanning, container builds, and zero-downtime blue/green deployments.",
        "modules": ["Git Workflows", "Build & Test Automation", "Artifact Registries", "Blue/Green & Canary Releases"],
    },
    {
        "id": "CRS-406",
        "title": "Cloud Architecture Fundamentals",
        "domain": "Cloud & DevOps",
        "difficulty": "Intermediate",
        "format": "Reading",
        "duration_hours": 15,
        "rating": 4.6,
        "provider": "CloudScale Academy",
        "skills": ["Cloud Architecture", "Networking", "System Design", "Security Basics"],
        "prerequisites": ["CRS-402"],
        "tags": ["aws", "gcp", "azure", "iam", "vpc", "serverless", "terraform", "cloud"],
        "description": "Design cost-efficient, fault-tolerant cloud environments spanning compute, storage, IAM, VPCs, serverless, and IaC.",
        "modules": ["Compute & Serverless", "VPC & IAM Security", "Storage & Managed DBs", "Cost & Resilience Patterns"],
    },
    {
        "id": "CRS-407",
        "title": "Observability, Metrics & SRE",
        "domain": "Cloud & DevOps",
        "difficulty": "Advanced",
        "format": "Mixed",
        "duration_hours": 13,
        "rating": 4.6,
        "provider": "ArchLab",
        "skills": ["Monitoring", "Cloud Architecture", "Kubernetes", "Incident Response"],
        "prerequisites": ["CRS-404"],
        "tags": ["prometheus", "grafana", "logs", "tracing", "slo", "sre", "alerting"],
        "description": "Instrument services with metrics, structured logs, and distributed traces backed by actionable SLOs and alerting.",
        "modules": ["The Three Pillars", "Prometheus & Dashboards", "Distributed Tracing", "SLOs & Error Budgets"],
    },

    # --- Cybersecurity (6) ---
    {
        "id": "CRS-501",
        "title": "Foundations of Cybersecurity & Threat Modeling",
        "domain": "Cybersecurity",
        "difficulty": "Beginner",
        "format": "Reading",
        "duration_hours": 10,
        "rating": 4.7,
        "provider": "ShieldWeb",
        "skills": ["Security Basics", "Threat Detection", "Risk Analysis"],
        "prerequisites": [],
        "tags": ["cia triad", "threat modeling", "risk", "security", "phishing", "defense"],
        "description": "Understand core security principles, attacker lifecycles, zero-trust basics, and structured threat modeling.",
        "modules": ["CIA Triad & Defense-in-Depth", "Common Attack Vectors", "STRIDE Threat Modeling", "Security Governance"],
    },
    {
        "id": "CRS-502",
        "title": "Applied Cryptography & PKI",
        "domain": "Cybersecurity",
        "difficulty": "Intermediate",
        "format": "Visual",
        "duration_hours": 13,
        "rating": 4.8,
        "provider": "ShieldWeb",
        "skills": ["Cryptography", "Security Basics", "Networking"],
        "prerequisites": ["CRS-501"],
        "tags": ["encryption", "aes", "rsa", "hashing", "tls", "certificates", "pki"],
        "description": "Learn symmetric/asymmetric encryption, cryptographic hashing, digital signatures, key exchange, and TLS certificates.",
        "modules": ["Hashing & Salting", "Symmetric Ciphers (AES)", "Public Key & RSA/ECC", "PKI & TLS Handshakes"],
    },
    {
        "id": "CRS-503",
        "title": "Web Application Security & OWASP Top 10",
        "domain": "Cybersecurity",
        "difficulty": "Intermediate",
        "format": "Hands-On",
        "duration_hours": 15,
        "rating": 4.9,
        "provider": "ShieldWeb",
        "skills": ["Web Security", "Authentication", "REST APIs", "Ethical Hacking"],
        "prerequisites": ["CRS-501", "CRS-304"],
        "tags": ["owasp", "sqli", "xss", "ssrf", "idor", "burp", "web security"],
        "description": "Discover, exploit ethically in sandboxes, and remediate SQL injection, XSS, SSRF, broken access control, and misconfigurations.",
        "modules": ["Injection & SQLi", "XSS & Browser Defenses", "Broken Auth & IDOR", "Secure Code Remediation"],
    },
    {
        "id": "CRS-504",
        "title": "Ethical Hacking & Penetration Testing",
        "domain": "Cybersecurity",
        "difficulty": "Advanced",
        "format": "Hands-On",
        "duration_hours": 20,
        "rating": 4.8,
        "provider": "NetCore Lab",
        "skills": ["Ethical Hacking", "Networking", "Linux", "Web Security"],
        "prerequisites": ["CRS-401", "CRS-402", "CRS-503"],
        "tags": ["pentesting", "nmap", "recon", "exploitation", "red team", "ctf"],
        "description": "Conduct authorized reconnaissance, vulnerability scanning, privilege escalation labs, and clear remediation reporting.",
        "modules": ["Scoping & Reconnaissance", "Scanning & Enumeration", "Exploitation Labs", "Executive Reporting"],
    },
    {
        "id": "CRS-505",
        "title": "Security Monitoring & Incident Response",
        "domain": "Cybersecurity",
        "difficulty": "Intermediate",
        "format": "Mixed",
        "duration_hours": 14,
        "rating": 4.7,
        "provider": "ShieldWeb",
        "skills": ["Incident Response", "Threat Detection", "Linux", "Monitoring"],
        "prerequisites": ["CRS-501", "CRS-401"],
        "tags": ["siem", "soc", "logs", "incident response", "triage", "blue team"],
        "description": "Build SOC triage playbooks, correlate suspicious telemetry, contain active incidents, and conduct blameless postmortems.",
        "modules": ["SIEM & Log Correlation", "Alert Triage Playbooks", "Containment & Eradication", "Forensics & Postmortems"],
    },
    {
        "id": "CRS-506",
        "title": "AI-Driven Threat Detection",
        "domain": "Cybersecurity",
        "difficulty": "Advanced",
        "format": "Mixed",
        "duration_hours": 16,
        "rating": 4.7,
        "provider": "EduPulse Research",
        "skills": ["Threat Detection", "Machine Learning", "Security Basics", "Python"],
        "prerequisites": ["CRS-505", "CRS-102"],
        "tags": ["intrusion detection", "anomaly", "malware", "ai security", "ml"],
        "description": "Apply anomaly detection and supervised classifiers to network traffic and authentication logs for proactive threat hunting.",
        "modules": ["Security Feature Extraction", "Intrusion Detection Models", "Phishing Text Classifiers", "Adversarial Robustness"],
    },

    # --- Algorithms & Core CS (7) ---
    {
        "id": "CRS-601",
        "title": "Data Structures & Algorithms in Python",
        "domain": "Algorithms & Core CS",
        "difficulty": "Beginner",
        "format": "Hands-On",
        "duration_hours": 20,
        "rating": 4.9,
        "provider": "AlgoForge",
        "skills": ["Algorithms", "Data Structures", "Python", "Complexity Analysis"],
        "prerequisites": [],
        "tags": ["dsa", "arrays", "linked list", "trees", "stacks", "queues", "big o", "sorting"],
        "description": "Build rock-solid problem-solving speed across arrays, hash maps, linked lists, stacks, queues, trees, and sorting.",
        "modules": ["Big-O & Arrays", "Hash Maps & Linked Lists", "Stacks, Queues & Trees", "Sorting & Binary Search"],
    },
    {
        "id": "CRS-602",
        "title": "Graphs, Greedy & Dynamic Programming",
        "domain": "Algorithms & Core CS",
        "difficulty": "Intermediate",
        "format": "Visual",
        "duration_hours": 18,
        "rating": 4.8,
        "provider": "AlgoForge",
        "skills": ["Algorithms", "Graph Theory", "Dynamic Programming", "Complexity Analysis"],
        "prerequisites": ["CRS-601"],
        "tags": ["graphs", "bfs", "dfs", "dijkstra", "dp", "dynamic programming", "greedy", "topological"],
        "description": "Master shortest paths, topological ordering, greedy proofs, and dynamic programming patterns with step-by-step traces.",
        "modules": ["Graph Traversals (BFS/DFS)", "Shortest Paths & MST", "Greedy Strategies", "Dynamic Programming Patterns"],
    },
    {
        "id": "CRS-603",
        "title": "Operating Systems & Concurrency",
        "domain": "Algorithms & Core CS",
        "difficulty": "Intermediate",
        "format": "Reading",
        "duration_hours": 16,
        "rating": 4.7,
        "provider": "AlgoForge",
        "skills": ["Operating Systems", "Concurrency", "Linux"],
        "prerequisites": ["CRS-601"],
        "tags": ["os", "threads", "processes", "deadlocks", "memory", "scheduling", "paging"],
        "description": "Explore CPU scheduling, virtual memory, synchronization primitives, deadlocks, and filesystem internals.",
        "modules": ["Processes & Threads", "Scheduling Algorithms", "Mutexes & Deadlocks", "Virtual Memory & Paging"],
    },
    {
        "id": "CRS-604",
        "title": "Database Internals & Indexing",
        "domain": "Algorithms & Core CS",
        "difficulty": "Advanced",
        "format": "Reading",
        "duration_hours": 15,
        "rating": 4.8,
        "provider": "DataForge",
        "skills": ["Database Design", "SQL", "System Design", "Data Structures"],
        "prerequisites": ["CRS-202", "CRS-601"],
        "tags": ["b-tree", "lsm", "acid", "transactions", "wal", "isolation", "storage"],
        "description": "Go under the hood of RDBMS and NoSQL engines: B-Trees, LSM trees, write-ahead logs, MVCC, and transaction isolation.",
        "modules": ["Storage Engines & B-Trees", "Write-Ahead Logging", "Transactions & MVCC", "Distributed Replication"],
    },
    {
        "id": "CRS-605",
        "title": "Software Engineering & Design Patterns",
        "domain": "Algorithms & Core CS",
        "difficulty": "Intermediate",
        "format": "Mixed",
        "duration_hours": 13,
        "rating": 4.6,
        "provider": "StackFoundry",
        "skills": ["Software Architecture", "Testing", "Git"],
        "prerequisites": ["CRS-601"],
        "tags": ["solid", "design patterns", "oop", "clean code", "refactoring", "uml"],
        "description": "Write extensible, readable software guided by SOLID principles, GoF design patterns, clean architecture, and refactoring.",
        "modules": ["SOLID Principles", "Creational & Structural Patterns", "Behavioral Patterns", "Refactoring Legacy Code"],
    },
    {
        "id": "CRS-606",
        "title": "Discrete Math & Logic for Computing",
        "domain": "Algorithms & Core CS",
        "difficulty": "Beginner",
        "format": "Reading",
        "duration_hours": 12,
        "rating": 4.5,
        "provider": "AlgoForge",
        "skills": ["Linear Algebra", "Graph Theory", "Statistics", "Logic"],
        "prerequisites": [],
        "tags": ["sets", "logic", "proofs", "combinatorics", "graphs", "discrete math"],
        "description": "Strengthen formal reasoning with propositional logic, sets, induction, combinatorics, and graph foundations.",
        "modules": ["Propositional Logic", "Sets & Relations", "Induction & Proofs", "Combinatorics & Graphs"],
    },
    {
        "id": "CRS-607",
        "title": "Technical Interview & Problem Solving Lab",
        "domain": "Algorithms & Core CS",
        "difficulty": "Advanced",
        "format": "Hands-On",
        "duration_hours": 14,
        "rating": 4.8,
        "provider": "AlgoForge",
        "skills": ["Algorithms", "Data Structures", "System Design", "Communication"],
        "prerequisites": ["CRS-602"],
        "tags": ["interview", "coding", "leetcode", "patterns", "mock", "problem solving"],
        "description": "Practice timed coding patterns, sliding window, backtracking, complexity trade-offs, and structured technical explanations.",
        "modules": ["Two Pointers & Sliding Window", "Backtracking & Heaps", "Timed Mock Drills", "Communication Frameworks"],
    },
]

# 30 Diagnostic Quiz Questions across all 6 domains
QUIZ_QUESTIONS = [
    # AI & ML
    {
        "id": "Q1", "domain": "Artificial Intelligence & ML", "skill": "Machine Learning", "difficulty": "Beginner",
        "question": "Which evaluation metric is most informative when predicting a rare disease on a heavily imbalanced dataset (1% positive)?",
        "options": ["Raw Accuracy", "F1-Score / Precision-Recall AUC", "Mean Squared Error", "R-Squared"],
        "answer": 1,
        "explanation": "On imbalanced datasets, predicting the majority class yields 99% accuracy. Precision-Recall AUC and F1-Score directly measure positive class detection quality."
    },
    {
        "id": "Q2", "domain": "Artificial Intelligence & ML", "skill": "Recommender Systems", "difficulty": "Intermediate",
        "question": "Which technique best addresses the 'item cold-start' problem for a brand-new course with zero ratings?",
        "options": ["Pure User-User Collaborative Filtering", "Random shuffling", "Content-Based Filtering using metadata & TF-IDF", "Dropping the course from the catalog"],
        "answer": 2,
        "explanation": "Content-based filtering compares course descriptions, tags, and skills directly, so new items with no ratings can still be accurately recommended."
    },
    {
        "id": "Q3", "domain": "Artificial Intelligence & ML", "skill": "Deep Learning", "difficulty": "Intermediate",
        "question": "What is the primary purpose of Dropout during neural network training?",
        "options": ["Speed up inference on GPUs", "Increase dataset size", "Reduce overfitting by randomly deactivating neurons", "Convert classification to regression"],
        "answer": 2,
        "explanation": "Dropout randomly zeroes activations during training, preventing neurons from co-adapting and improving generalization."
    },
    {
        "id": "Q4", "domain": "Artificial Intelligence & ML", "skill": "NLP", "difficulty": "Intermediate",
        "question": "In TF-IDF weighting, what does high IDF (Inverse Document Frequency) indicate about a term?",
        "options": ["It appears in almost every document", "It is rare across the corpus and more discriminative", "It is always a stop word", "It has the highest character length"],
        "answer": 1,
        "explanation": "IDF down-weights frequent words like 'course' or 'learn' and boosts rare domain-specific terms like 'backpropagation' or 'kubernetes'."
    },
    {
        "id": "Q5", "domain": "Artificial Intelligence & ML", "skill": "Linear Algebra", "difficulty": "Beginner",
        "question": "Cosine similarity between two non-zero vectors measures:",
        "options": ["The Euclidean distance between endpoints", "The cosine of the angle between their directions", "The product of their magnitudes", "The difference in their lengths"],
        "answer": 1,
        "explanation": "Cosine similarity ranges from -1 to 1 (0 to 1 for non-negative TF-IDF vectors) and captures directional similarity regardless of document length."
    },
    {
        "id": "Q6", "domain": "Artificial Intelligence & ML", "skill": "Model Evaluation", "difficulty": "Advanced",
        "question": "Why is NDCG@K preferred over simple Precision@K when evaluating ranked recommendations?",
        "options": ["It ignores irrelevant items", "It rewards placing the most relevant items near the top of the list", "It works without ground truth labels", "It always produces values greater than 1"],
        "answer": 1,
        "explanation": "Normalized Discounted Cumulative Gain applies a logarithmic position discount, rewarding rank 1 hits higher than rank 5 hits."
    },

    # Data Science
    {
        "id": "Q7", "domain": "Data Science & Analytics", "skill": "SQL", "difficulty": "Beginner",
        "question": "Which SQL clause filters grouped aggregate results (e.g., courses with more than 50 learners)?",
        "options": ["WHERE", "GROUP BY", "HAVING", "ORDER BY"],
        "answer": 2,
        "explanation": "WHERE filters individual rows before aggregation; HAVING filters groups after GROUP BY."
    },
    {
        "id": "Q8", "domain": "Data Science & Analytics", "skill": "Statistics", "difficulty": "Intermediate",
        "question": "A p-value of 0.02 in an A/B test with significance level α = 0.05 means:",
        "options": ["There is a 98% chance the variant is globally optimal", "If the null hypothesis were true, observing data this extreme occurs ~2% of the time", "The test failed to gather enough data", "The effect size is guaranteed to be large"],
        "answer": 1,
        "explanation": "A p-value quantifies how surprising the observed result is under the null hypothesis, not the probability the hypothesis itself is true."
    },
    {
        "id": "Q9", "domain": "Data Science & Analytics", "skill": "Exploratory Analysis", "difficulty": "Beginner",
        "question": "When a numeric salary column has extreme billionaire outliers, which measure best represents a typical value?",
        "options": ["Arithmetic Mean", "Median", "Range", "Variance"],
        "answer": 1,
        "explanation": "The median is robust against extreme outliers, whereas the mean is heavily skewed toward the tail."
    },
    {
        "id": "Q10", "domain": "Data Science & Analytics", "skill": "Feature Engineering", "difficulty": "Intermediate",
        "question": "Which mistake causes 'data leakage' during machine learning model validation?",
        "options": ["Using cross-validation", "Fitting a scaler/imputer on the entire dataset before splitting train/test", "Encoding categories with one-hot vectors", "Evaluating on a holdout set"],
        "answer": 1,
        "explanation": "Preprocessing statistics must be fit strictly on the training fold so test set distribution information never leaks into training."
    },
    {
        "id": "Q11", "domain": "Data Science & Analytics", "skill": "Data Visualization", "difficulty": "Beginner",
        "question": "Which chart is best suited to show the correlation between two continuous variables (e.g., study hours vs. quiz score)?",
        "options": ["Pie Chart", "Scatter Plot", "Stacked Area Chart", "Donut Chart"],
        "answer": 1,
        "explanation": "Scatter plots expose linear/non-linear relationships, clusters, and outliers between two continuous numeric axes."
    },

    # Web & Full-Stack
    {
        "id": "Q12", "domain": "Web & Full-Stack Dev", "skill": "REST APIs", "difficulty": "Beginner",
        "question": "Which HTTP status code indicates a resource was successfully created on the server?",
        "options": ["200 OK", "201 Created", "204 No Content", "302 Found"],
        "answer": 1,
        "explanation": "201 Created is the standard REST response after a POST request creates a new persistent resource."
    },
    {
        "id": "Q13", "domain": "Web & Full-Stack Dev", "skill": "JavaScript", "difficulty": "Intermediate",
        "question": "What does `await` do inside an `async` JavaScript function?",
        "options": ["Blocks the entire browser thread", "Pauses that async function until the Promise settles without blocking the event loop", "Automatically retries failed requests", "Converts JSON strings to HTML"],
        "answer": 1,
        "explanation": "`await` yields control back to the event loop until the Promise resolves or rejects, keeping the UI responsive."
    },
    {
        "id": "Q14", "domain": "Web & Full-Stack Dev", "skill": "React", "difficulty": "Intermediate",
        "question": "In React, why should list items have stable unique `key` props instead of random numbers?",
        "options": ["To style them with CSS Grid", "So React can reconcile updates without remounting unchanged DOM nodes", "To make API calls faster", "Because JSX forbids array indices"],
        "answer": 1,
        "explanation": "Stable keys let React's diffing algorithm preserve component state and update only changed items."
    },
    {
        "id": "Q15", "domain": "Web & Full-Stack Dev", "skill": "HTML/CSS", "difficulty": "Beginner",
        "question": "Which CSS layout system excels at two-dimensional layouts with both rows and columns simultaneously?",
        "options": ["CSS Float", "CSS Grid", "Position Absolute", "Inline-Block"],
        "answer": 1,
        "explanation": "CSS Grid handles explicit row and column tracks simultaneously, making dashboard layouts clean and responsive."
    },
    {
        "id": "Q16", "domain": "Web & Full-Stack Dev", "skill": "System Design", "difficulty": "Advanced",
        "question": "Why is a distributed cache (like Redis) placed in front of a relational database for read-heavy endpoints?",
        "options": ["To replace backups permanently", "To serve hot reads from memory with sub-millisecond latency and offload the DB", "To increase disk write amplification", "To disable SQL indexing"],
        "answer": 1,
        "explanation": "In-memory caching absorbs repeated reads for popular items, dramatically reducing latency and database load."
    },

    # Cloud & DevOps
    {
        "id": "Q17", "domain": "Cloud & DevOps", "skill": "Docker", "difficulty": "Beginner",
        "question": "What is the key difference between a Docker image and a Docker container?",
        "options": ["Images run only on Linux, containers only on Windows", "An image is an immutable blueprint; a container is a running instance of it", "Containers cannot expose ports", "Images contain only source code without dependencies"],
        "answer": 1,
        "explanation": "An image packages code, runtime, and dependencies as read-only layers; a container executes that image with a writable layer."
    },
    {
        "id": "Q18", "domain": "Cloud & DevOps", "skill": "Networking", "difficulty": "Beginner",
        "question": "Which protocol resolves human-readable domain names (like example.edu) to IP addresses?",
        "options": ["HTTP", "DNS", "SSH", "FTP"],
        "answer": 1,
        "explanation": "The Domain Name System (DNS) translates domain names into routable IPv4/IPv6 addresses."
    },
    {
        "id": "Q19", "domain": "Cloud & DevOps", "skill": "Kubernetes", "difficulty": "Advanced",
        "question": "In Kubernetes, which object ensures a desired number of identical Pod replicas stay running across nodes?",
        "options": ["ConfigMap", "Deployment", "Secret", "Namespace"],
        "answer": 1,
        "explanation": "A Deployment manages ReplicaSets declaratively, restarting failed pods and enabling rolling updates."
    },
    {
        "id": "Q20", "domain": "Cloud & DevOps", "skill": "Linux", "difficulty": "Beginner",
        "question": "What permission does `chmod 600 secret.key` grant?",
        "options": ["Read/write/execute for everyone", "Read/write for the owner only; no access for group or others", "Read-only for everyone", "Execute-only for owner"],
        "answer": 1,
        "explanation": "6 (rw-) for owner, 0 (---) for group, 0 (---) for others — standard for private SSH keys."
    },
    {
        "id": "Q21", "domain": "Cloud & DevOps", "skill": "CI/CD", "difficulty": "Intermediate",
        "question": "What is the main advantage of a Canary deployment strategy?",
        "options": ["It skips automated testing", "It routes a small fraction of live traffic to the new version to catch issues early", "It shuts down the entire service during updates", "It permanently runs two database engines"],
        "answer": 1,
        "explanation": "Canary releases minimize blast radius by validating new builds on a small slice of users before full rollout."
    },

    # Cybersecurity
    {
        "id": "Q22", "domain": "Cybersecurity", "skill": "Web Security", "difficulty": "Intermediate",
        "question": "What is the most effective primary defense against SQL Injection attacks?",
        "options": ["Hiding database table names", "Using parameterized queries / prepared statements", "Client-side JavaScript validation only", "Encoding URLs in Base64"],
        "answer": 1,
        "explanation": "Parameterized queries strictly separate SQL code structure from user-supplied data so input can never alter the query AST."
    },
    {
        "id": "Q23", "domain": "Cybersecurity", "skill": "Cryptography", "difficulty": "Beginner",
        "question": "How should user passwords be stored in a production authentication database?",
        "options": ["Plaintext behind a firewall", "Reversible AES encryption with one shared key", "Slow salted cryptographic hash (e.g., bcrypt or Argon2)", "MD5 without salt"],
        "answer": 2,
        "explanation": "Adaptive salted hashes like Argon2 or bcrypt resist rainbow tables and brute-force GPU cracking."
    },
    {
        "id": "Q24", "domain": "Cybersecurity", "skill": "Security Basics", "difficulty": "Beginner",
        "question": "Which pillar of the CIA triad focuses on preventing unauthorized modification of data?",
        "options": ["Confidentiality", "Integrity", "Availability", "Authentication"],
        "answer": 1,
        "explanation": "Integrity ensures data remains accurate, authentic, and unaltered in transit or at rest."
    },
    {
        "id": "Q25", "domain": "Cybersecurity", "skill": "Incident Response", "difficulty": "Intermediate",
        "question": "After detecting an actively compromised workstation on a corporate network, what is the recommended immediate containment step?",
        "options": ["Wipe the disk immediately before preserving evidence", "Isolate the host from the network while keeping volatile forensics intact", "Ignore it until next week's patch cycle", "Email all employees the attacker's IP"],
        "answer": 1,
        "explanation": "Network isolation stops lateral movement and exfiltration while preserving memory/logs for root-cause investigation."
    },

    # Algorithms & Core CS
    {
        "id": "Q26", "domain": "Algorithms & Core CS", "skill": "Complexity Analysis", "difficulty": "Beginner",
        "question": "What is the worst-case time complexity of binary search on a sorted array of n elements?",
        "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
        "answer": 1,
        "explanation": "Binary search halves the remaining search space on every comparison, yielding logarithmic O(log n) runtime."
    },
    {
        "id": "Q27", "domain": "Algorithms & Core CS", "skill": "Data Structures", "difficulty": "Beginner",
        "question": "Which data structure operates on a Last-In, First-Out (LIFO) principle?",
        "options": ["Queue", "Stack", "Hash Table", "Min-Heap"],
        "answer": 1,
        "explanation": "A Stack pushes and pops from the top element, ideal for function call frames and undo histories."
    },
    {
        "id": "Q28", "domain": "Algorithms & Core CS", "skill": "Graph Theory", "difficulty": "Intermediate",
        "question": "Which algorithm guarantees the shortest path in an unweighted graph?",
        "options": ["Depth-First Search (DFS)", "Breadth-First Search (BFS)", "Kruskal's MST", "Bubble Sort"],
        "answer": 1,
        "explanation": "BFS explores vertices level by level in increasing edge distance from the source."
    },
    {
        "id": "Q29", "domain": "Algorithms & Core CS", "skill": "Dynamic Programming", "difficulty": "Advanced",
        "question": "Which two properties signal that a problem can be solved efficiently with Dynamic Programming?",
        "options": ["Sorted input and unique keys", "Optimal substructure and overlapping subproblems", "Random sampling and independence", "Constant memory and recursion limit"],
        "answer": 1,
        "explanation": "Caching repeated overlapping subproblems avoids exponential recomputation when building optimal global solutions."
    },
    {
        "id": "Q30", "domain": "Algorithms & Core CS", "skill": "Database Design", "difficulty": "Intermediate",
        "question": "Why do relational databases frequently use B-Tree indexes on primary and lookup keys?",
        "options": ["They eliminate all disk storage", "They keep keys sorted for fast O(log n) lookups and range scans", "They prevent SQL syntax errors", "They automatically encrypt row data"],
        "answer": 1,
        "explanation": "Balanced B-Trees minimize disk page reads for both exact matches and range queries (`BETWEEN`, `ORDER BY`)."
    },
]

# Pre-seeded demo student accounts shown prominently on login/switcher
DEMO_USERS = [
    {
        "id": "USR-DEMO-1",
        "name": "Aarav Sharma",
        "email": "aarav@edupulse.edu",
        "password": "demo",
        "role": "student",
        "persona": "Aspiring ML Engineer",
        "target_track": "ml_engineer",
        "level": "Beginner",
        "learning_style": "Hands-On",
        "weekly_hours": 10,
        "interests": ["Artificial Intelligence & ML", "Data Science & Analytics"],
        "bio": "Final-year CS undergrad transitioning from Python basics into Machine Learning and Recommender Systems.",
        "streak_days": 9,
        "initial_skills": {
            "Python": 0.72, "Linear Algebra": 0.45, "Statistics": 0.42,
            "Machine Learning": 0.30, "Deep Learning": 0.15, "NLP": 0.12,
            "SQL": 0.58, "Exploratory Analysis": 0.55, "Data Visualization": 0.50,
            "Algorithms": 0.52, "Data Structures": 0.54, "Model Evaluation": 0.25,
            "MLOps": 0.10, "Recommender Systems": 0.22,
        },
        "completed": ["CRS-101", "CRS-201", "CRS-601"],
        "enrolled": ["CRS-102", "CRS-202"],
        "bookmarked": ["CRS-105", "CRS-104"],
        "ratings": {"CRS-101": 5, "CRS-201": 4, "CRS-601": 5, "CRS-102": 5},
    },
    {
        "id": "USR-DEMO-2",
        "name": "Priya Nair",
        "email": "priya@edupulse.edu",
        "password": "demo",
        "role": "student",
        "persona": "Full-Stack Developer",
        "target_track": "fullstack_dev",
        "level": "Intermediate",
        "learning_style": "Visual",
        "weekly_hours": 12,
        "interests": ["Web & Full-Stack Dev", "Cloud & DevOps"],
        "bio": "Building modern React & API products and preparing for scalable system design interviews.",
        "streak_days": 14,
        "initial_skills": {
            "HTML/CSS": 0.88, "JavaScript": 0.80, "React": 0.74, "REST APIs": 0.68,
            "SQL": 0.62, "Node.js": 0.66, "System Design": 0.36, "Testing": 0.40,
            "Docker": 0.32, "Authentication": 0.55, "Web Security": 0.35, "CI/CD": 0.28,
        },
        "completed": ["CRS-301", "CRS-302", "CRS-303", "CRS-304", "CRS-202"],
        "enrolled": ["CRS-305", "CRS-403"],
        "bookmarked": ["CRS-307", "CRS-405"],
        "ratings": {"CRS-301": 5, "CRS-302": 5, "CRS-303": 5, "CRS-304": 4, "CRS-202": 4},
    },
    {
        "id": "USR-DEMO-3",
        "name": "Rohan Verma",
        "email": "rohan@edupulse.edu",
        "password": "demo",
        "role": "student",
        "persona": "Cyber & Cloud Explorer",
        "target_track": "cyber_analyst",
        "level": "Intermediate",
        "learning_style": "Mixed",
        "weekly_hours": 8,
        "interests": ["Cybersecurity", "Cloud & DevOps", "Artificial Intelligence & ML"],
        "bio": "Security enthusiast combining network defense, incident response, and AI-based anomaly detection.",
        "streak_days": 6,
        "initial_skills": {
            "Networking": 0.76, "Linux": 0.78, "Security Basics": 0.82,
            "Cryptography": 0.58, "Web Security": 0.60, "Ethical Hacking": 0.40,
            "Incident Response": 0.45, "Threat Detection": 0.38, "Machine Learning": 0.32,
            "Python": 0.58, "Docker": 0.48,
        },
        "completed": ["CRS-401", "CRS-402", "CRS-501", "CRS-502"],
        "enrolled": ["CRS-503", "CRS-505"],
        "bookmarked": ["CRS-506", "CRS-504"],
        "ratings": {"CRS-401": 5, "CRS-402": 5, "CRS-501": 4, "CRS-502": 5},
    },
]


def generate_synthetic_learners(seed: int = 42, count: int = 32):
    """
    Generate realistic synthetic learner profiles + interactions across 6 domain clusters
    so Collaborative Filtering, K-Means Clustering, and Evaluation Metrics are genuine.
    """
    rng = random.Random(seed)
    domain_groups = [
        (["CRS-101", "CRS-102", "CRS-103", "CRS-104", "CRS-105", "CRS-106", "CRS-107", "CRS-108", "CRS-201", "CRS-203", "CRS-601"],
         "ml_engineer", ["Artificial Intelligence & ML", "Data Science & Analytics"]),
        (["CRS-201", "CRS-202", "CRS-203", "CRS-204", "CRS-205", "CRS-206", "CRS-207", "CRS-102", "CRS-105", "CRS-604"],
         "data_analyst", ["Data Science & Analytics", "Artificial Intelligence & ML"]),
        (["CRS-301", "CRS-302", "CRS-303", "CRS-304", "CRS-305", "CRS-306", "CRS-307", "CRS-202", "CRS-403", "CRS-605"],
         "fullstack_dev", ["Web & Full-Stack Dev", "Cloud & DevOps"]),
        (["CRS-401", "CRS-402", "CRS-403", "CRS-404", "CRS-405", "CRS-406", "CRS-407", "CRS-307", "CRS-107", "CRS-603"],
         "cloud_devops", ["Cloud & DevOps", "Algorithms & Core CS"]),
        (["CRS-501", "CRS-502", "CRS-503", "CRS-504", "CRS-505", "CRS-506", "CRS-401", "CRS-402", "CRS-305", "CRS-102"],
         "cyber_analyst", ["Cybersecurity", "Cloud & DevOps"]),
        (["CRS-601", "CRS-602", "CRS-603", "CRS-604", "CRS-605", "CRS-606", "CRS-607", "CRS-307", "CRS-101", "CRS-202"],
         "fullstack_dev", ["Algorithms & Core CS", "Web & Full-Stack Dev"]),
    ]

    first_names = [
        "Ananya", "Vikram", "Sneha", "Kabir", "Meera", "Arjun", "Divya", "Karan",
        "Nisha", "Siddharth", "Tanvi", "Aditya", "Riya", "Nikhil", "Pooja", "Varun",
        "Ishita", "Manav", "Shreya", "Deepak", "Neha", "Rahul", "Kavya", "Suresh",
        "Aisha", "Dev", "Zoya", "Harsh", "Maya", "Om", "Tara", "Pranav"
    ]

    all_course_ids = [c["id"] for c in COURSES]
    learners = []
    for i in range(count):
        cluster_idx = i % len(domain_groups)
        core_courses, track, interests = domain_groups[cluster_idx]
        name = f"{first_names[i % len(first_names)]} L{i + 1}"
        level = rng.choice(DIFFICULTY_LEVELS)
        style = rng.choice(LEARNING_STYLES)
        weekly_hours = rng.randint(4, 18)

        # Sample 5–8 core domain courses + 1–2 cross-domain exploratory courses
        k_core = rng.randint(5, min(8, len(core_courses)))
        chosen_core = rng.sample(core_courses, k_core)
        other_pool = [cid for cid in all_course_ids if cid not in core_courses]
        chosen_extra = rng.sample(other_pool, rng.randint(1, 2))
        interacted = chosen_core + chosen_extra

        ratings = {}
        completed = []
        for cid in interacted:
            is_core = cid in core_courses
            if is_core:
                r = rng.choices([3, 4, 5], weights=[1, 3, 5])[0]
            else:
                r = rng.choices([2, 3, 4, 5], weights=[1, 3, 3, 1])[0]
            ratings[cid] = r
            if r >= 3 and rng.random() < 0.78:
                completed.append(cid)

        learners.append({
            "id": f"USR-SYN-{i + 1:02d}",
            "name": name,
            "email": f"learner{i + 1}@synth.edupulse.edu",
            "password": "synth",
            "role": "synthetic",
            "persona": f"Cluster {cluster_idx + 1} Learner",
            "target_track": track,
            "level": level,
            "learning_style": style,
            "weekly_hours": weekly_hours,
            "interests": interests,
            "bio": "Synthetic benchmark learner for collaborative filtering and clustering.",
            "streak_days": rng.randint(1, 21),
            "ratings": ratings,
            "completed": completed,
            "enrolled": [cid for cid in interacted if cid not in completed][:2],
            "bookmarked": [],
            "avg_quiz_score": round(rng.uniform(0.45, 0.94), 2),
        })
    return learners
