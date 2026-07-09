<div align="center">

# 🍏 BioBalance

### Plataforma Integral de Salud y Nutrición impulsada por IA

Ecosistema tecnológico enfocado en el monitoreo inteligente de la salud, nutrición y actividad física, utilizando Inteligencia Artificial para el reconocimiento de alimentos, planificación de dietas y seguimiento de entrenamientos.

<p>
<img src="https://img.shields.io/badge/Vue.js-3-4FC08D?logo=vuedotjs&logoColor=white"/>
<img src="https://img.shields.io/badge/Vite-5.0-646CFF?logo=vite&logoColor=white"/>
<img src="https://img.shields.io/badge/FastAPI-1.0-009688?logo=fastapi&logoColor=white"/>
<img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/PyTorch-EE4C2C?logo=pytorch&logoColor=white"/>
<img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white"/>
<img src="https://img.shields.io/badge/License-Academic-success"/>
</p>

</div>

---

# 📖 Contextualización

**BioBalance** es un sistema inteligente e integral para el bienestar personal.

Este proyecto fue desarrollado para unificar el monitoreo de la nutrición y el ejercicio mediante una plataforma web que incluye:

- 📸 Escáner de alimentos con Inteligencia Artificial (reconocimiento visual de comidas).
- 🥗 Generador de planes de dieta personalizados.
- 🏋️ Sistema de registro y seguimiento de entrenamientos.
- 📊 Dashboard de telemetría y progreso de salud en tiempo real.
- 🤖 Integración con modelos de IA (Gemini, Clarifai, Visión Local con PyTorch).

La plataforma ayuda a los usuarios a mantener un control detallado de su ingesta calórica, macronutrientes, hidratación y rutinas físicas de una manera sencilla y altamente automatizada.

---

# ✨ Características

- 📸 Escáner IA para análisis nutricional a partir de imágenes.
- 📊 Dashboard interactivo de salud (telemetría y progreso).
- 🥗 Gestión de dietas y registro de comidas (Food Log).
- 🏋️ Control de rutinas de ejercicio (Workouts).
- 💧 Monitor de hidratación.
- 📱 Diseño completamente responsivo y moderno.
- 🔐 Autenticación segura de usuarios.
- ⚡ Arquitectura rápida y eficiente (Vue 3 + FastAPI).

---

# 🚀 Stack Tecnológico

<div align="center">

<img src="https://skillicons.dev/icons?i=vue,vite,js,html,css,python,fastapi,sqlite,pytorch,git,github,vscode" />

</div>

---

# 🛠 Tecnologías Utilizadas

| Tecnología | Descripción |
|------------|-------------|
| <img src="https://skillicons.dev/icons?i=vue" width="28"/> **Vue 3** | Framework progresivo de JavaScript utilizado para construir la interfaz de usuario interactiva del frontend. |
| <img src="https://skillicons.dev/icons?i=vite" width="28"/> **Vite** | Herramienta de frontend superrápida para el empaquetado y desarrollo del proyecto web. |
| <img src="https://skillicons.dev/icons?i=js" width="28"/> **JavaScript & Pinia** | Utilizado para la lógica y la gestión global del estado de la aplicación. |
| <img src="https://skillicons.dev/icons?i=python" width="28"/> **Python 3** | Lenguaje de programación principal para la lógica del backend y los servicios de IA. |
| <img src="https://skillicons.dev/icons?i=fastapi" width="28"/> **FastAPI** | Framework web moderno y rápido para construir las APIs REST del backend. |
| <img src="https://skillicons.dev/icons?i=sqlite" width="28"/> **SQLite / SQLAlchemy** | Motor de base de datos y ORM para almacenar la información de usuarios, dietas y entrenamientos. |
| <img src="https://skillicons.dev/icons?i=pytorch" width="28"/> **PyTorch** | Librería de Machine Learning utilizada para los modelos de visión local (Local Vision). |
| 🤖 **AI APIs** | Integración con servicios de inteligencia artificial como Gemini Vision y Clarifai. |
| 📦 **NPM & Pip** | Gestión de dependencias y librerías tanto en frontend como en backend. |

---

# 📂 Estructura del Proyecto

```text
BioBalance/
│
├── backend/                  # Servidor y API
│   ├── app/
│   │   ├── api/              # Endpoints (auth, diet, scan, telemetry, workouts)
│   │   ├── core/             # Configuración y seguridad
│   │   ├── db/               # Configuración de base de datos (SQLAlchemy)
│   │   ├── models/           # Modelos de datos (Tablas)
│   │   ├── schemas/          # Esquemas Pydantic
│   │   ├── services/         # Lógica de negocio (IA, Calculadoras, APIs externas)
│   │   └── main.py           # Archivo principal de FastAPI
│   ├── install.py
│   ├── migrate.py
│   └── tests...              # Scripts de prueba de IA y API
│
├── frontend/                 # Aplicación Web (SPA)
│   ├── public/               # Recursos estáticos (iconos, imágenes)
│   ├── src/
│   │   ├── assets/           # Estilos e imágenes
│   │   ├── components/       # Componentes Vue reutilizables (Sidebar, etc.)
│   │   ├── pages/            # Vistas (Dashboard, Scanner, Diet, Workouts, etc.)
│   │   ├── router/           # Configuración de rutas (Vue Router)
│   │   ├── services/         # Llamadas a la API de backend (Axios)
│   │   ├── stores/           # Gestión de estado (Pinia)
│   │   ├── App.vue           # Componente raíz
│   │   └── main.js           # Punto de entrada de Vue
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

---

# ⚙️ Instalación y Ejecución

## 1️⃣ Clonar el repositorio

```bash
git clone https://github.com/NicolasPonceH/BioBalance.git
cd BioBalance
```

## 2️⃣ Backend (FastAPI)

```bash
cd backend
# Crear entorno virtual (opcional pero recomendado)
python -m venv venv
# Activar entorno virtual
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
# source venv/bin/activate

# Instalar dependencias (asumiendo que hay un requirements.txt, de lo contrario instala los paquetes base)
pip install fastapi "uvicorn[standard]" sqlalchemy pydantic python-dotenv
python install.py # Para instalar dependencias específicas como PyTorch

# Ejecutar migraciones (crear la BD)
python migrate.py

# Iniciar servidor
uvicorn app.main:app --reload
# El servidor correrá en http://localhost:8000
```

## 3️⃣ Frontend (Vue 3 + Vite)

Abre otra terminal:

```bash
cd frontend

# Instalar dependencias
npm install

# Ejecutar el proyecto en modo desarrollo
npm run dev
# La aplicación abrirá en http://localhost:5173
```

---

# 🎯 Objetivos del Proyecto

- 🍏 Facilitar el seguimiento integral de la salud del usuario.
- 🤖 Demostrar la aplicación de la IA en la clasificación automática de alimentos.
- 📊 Ofrecer una experiencia de usuario rápida y fluida mediante un dashboard en tiempo real.
- 🏋️‍♂️ Mantener la motivación del usuario mediante métricas y progreso visual de dietas y rutinas.
- 🚀 Integrar tecnologías modernas (Vue 3, FastAPI, PyTorch) en un ecosistema cohesivo.

---

# 👨‍💻 Autor

## Nicolás Benjamín Ponce Hernández

Estudiante de Ingeniería en Informática apasionado por el desarrollo de software, inteligencia artificial, IoT y aplicaciones modernas.

### 🌐 GitHub
https://github.com/NicolasPonceH

---

# 📄 Licencia

Este proyecto fue desarrollado con fines académicos y demostrativos como parte del ecosistema **BioBalance**.

© 2026 Nicolás Benjamín Ponce Hernández.
