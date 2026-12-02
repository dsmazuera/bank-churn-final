# Taller Final - Bank Churn Analytics
## Leandro Avila - Diana Mazuera

### 1. Descripción del proyecto

Bank Churn Analytics es un sistema de predicción de abandono de clientes bancarios que implementa un proceso automatizado de integración y despliegue continuo (CI/CD). El sistema permite evaluar, validar y desplegar nuevas versiones de un modelo de Machine Learning en dos ambientes independientes: desarrollo (DEV) y producción (PROD).

La aplicación permite realizar predicciones individuales, consultar el historial de resultados y visualizar la distribución de clientes clasificados en abandono y permanencia.

### 2. Objetivos

- Implementar un sistema automatizado de despliegue de modelos de Machine Learning.
- Validar el funcionamiento y rendimiento del modelo mediante pruebas automatizadas.
- Gestionar ambientes independientes de desarrollo y producción.
- Garantizar la trazabilidad de las versiones del modelo y sus predicciones.
- Automatizar la construcción y el despliegue de contenedores Docker mediante GitHub Actions.

### 3. Dataset

Se utilizó el conjunto de datos Churn Modelling, disponible en Kaggle, que contiene información de 10.000 clientes bancarios.

Fuente:
https://www.kaggle.com/datasets/shrutimechlearn/churn-modelling

#### Variables predictoras

| Variable | Descripción |
|---|---|
| CreditScore | Puntaje crediticio |
| Age | Edad del cliente |
| Tenure | Antigüedad en el banco |
| Balance | Saldo bancario |
| NumOfProducts | Número de productos contratados |
| HasCrCard | Tarjeta de crédito |
| IsActiveMember | Estado de actividad del cliente |
| EstimatedSalary | Salario estimado |

#### Variable objetivo

Exited:

- 0: Permanencia del cliente.
- 1: Abandono del cliente.

#### Distribución de los datos

| Conjunto | Registros | Porcentaje |
|---|---:|---:|
| Entrenamiento | 7.000 | 70% |
| Validación | 1.500 | 15% |
| Prueba | 1.500 | 15% |
| Total | 10.000 | 100% |

Se realizó una división estratificada para conservar la distribución de las clases.

### 4. Modelos de Machine Learning

Se entrenaron dos versiones del algoritmo Random Forest, utilizando diferentes hiperparámetros.

#### Configuración de los modelos

| Hiperparámetro | V1 | V2 |
|---|---:|---:|
| n_estimators | 100 | 200 |
| max_depth | 8 | 12 |
| min_samples_leaf | 5 | 3 |
| class_weight | balanced | balanced |
| random_state | 42 | 42 |

#### Resultados sobre el conjunto de validación

| Métrica | Modelo V1 | Modelo V2 |
|---|---:|---:|
| Accuracy | 0.8120 | 0.8393 |
| Precision | 0.5297 | 0.6006 |
| Recall | 0.6993 | 0.6340 |
| F1-Score | 0.6028 | 0.6169 |
| ROC-AUC | 0.8572 | 0.8547 |

La versión V2 presenta mejoras en accuracy, precision y F1-Score, aunque registra una disminución en recall y una ligera reducción en ROC-AUC. Ambos modelos fueron exportados al formato ONNX para facilitar su integración con la aplicación y su ejecución en contenedores.

### 5. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python | Desarrollo de la solución |
| Scikit-learn | Entrenamiento de los modelos |
| Google Colab | Experimentación y entrenamiento |
| ONNX | Formato de almacenamiento del modelo |
| ONNX Runtime | Ejecución de predicciones |
| Streamlit | Interfaz de usuario |
| Altair | Visualización de resultados |
| Pytest | Pruebas automatizadas |
| GitHub | Control de versiones |
| GitHub Actions | Automatización CI/CD |
| Docker | Contenerización |
| Google Cloud Storage | Almacenamiento de modelos, datos y predicciones |
| Artifact Registry | Almacenamiento de imágenes Docker |
| Google Cloud Run | Despliegue de los ambientes |

### 6. Arquitectura del sistema

```mermaid
flowchart TD
    A[Google Colab] --> B[Modelos ONNX]
    B --> C[Google Cloud Storage]
    D[GitHub - Rama DEV] --> F[GitHub Actions]
    E[GitHub - Rama PROD] --> F
    C --> G[Test Model]
    F --> G
    G --> H{Pruebas exitosas}
    H -->|No| I[Detener despliegue]
    H -->|Sí| J[Build and Promote]
    C --> J
    J --> K[Docker]
    K --> L[Artifact Registry]
    L --> M[Cloud Run DEV]
    L --> N[Cloud Run PROD]
    M --> O[predicciones_dev.txt]
    N --> P[predicciones_prod.txt]
    O --> C
    P --> C
```

La rama que activa el pipeline determina el ambiente de destino del despliegue.

### 7. Estructura del repositorio

```text
bank-churn-final/
├── .github/
│   └── workflows/
│       └── deploy.yml
├── .streamlit/
│   └── config.toml
├── tests/
│   └── test_model.py
├── .gitignore
├── Dockerfile
├── README.md
├── app.py
├── model_config.json
├── predict.py
├── requirements.txt
└── storage.py
```

| Archivo | Descripción |
|---|---|
| app.py | Interfaz de usuario y visualización de resultados |
| predict.py | Carga y ejecución del modelo ONNX |
| storage.py | Gestión del almacenamiento de predicciones |
| model_config.json | Configuración de la versión del modelo |
| test_model.py | Pruebas automatizadas |
| deploy.yml | Configuración del pipeline CI/CD |
| Dockerfile | Construcción del contenedor |
| requirements.txt | Dependencias de Python |
| config.toml | Configuración visual de Streamlit |
| .gitignore | Exclusión de archivos del control de versiones |

### 8. Ambientes de despliegue

El proyecto cuenta con dos ramas y dos servicios independientes en Google Cloud Run.

#### Desarrollo (DEV)

Ambiente destinado a la validación de cambios y nuevas versiones del modelo.

- Rama: dev
- Servicio: bank-churn-dev
- Aplicación: https://bank-churn-dev-526920743994.us-central1.run.app

#### Producción (PROD)

Ambiente destinado a la ejecución de versiones aprobadas del modelo.

- Rama: prod
- Servicio: bank-churn-prod
- Aplicación: https://bank-churn-prod-526920743994.us-central1.run.app

### 9. Pipeline de integración y despliegue continuo

El pipeline se ejecuta automáticamente cuando se realiza un push sobre las ramas dev o prod.

#### Job 1: Test Model

Responsable de validar el modelo antes de autorizar su despliegue.

Actividades principales:

1. Obtener el código del repositorio.
2. Configurar el entorno de Python.
3. Instalar las dependencias.
4. Autenticarse en Google Cloud.
5. Descargar el modelo ONNX desde Cloud Storage.
6. Descargar el conjunto de datos de prueba.
7. Ejecutar las pruebas automatizadas mediante Pytest.

Las pruebas verifican:

- La capacidad del modelo para generar una respuesta válida.
- El cumplimiento de los criterios mínimos de rendimiento definidos en test_model.py.

Si alguna prueba falla, el proceso de despliegue se detiene.

#### Job 2: Build and Promote

Se ejecuta únicamente cuando el job Test Model finaliza exitosamente.

Actividades principales:

1. Descargar la versión correspondiente del modelo.
2. Construir la imagen Docker.
3. Publicar la imagen en Artifact Registry.
4. Desplegar el contenedor en Google Cloud Run.
5. Actualizar el servicio correspondiente a la rama que activó el pipeline.

Este proceso permite automatizar el despliegue sin realizar manualmente la construcción del contenedor ni la actualización del servicio.

### 10. Almacenamiento externo

Los modelos ONNX y los datos de prueba se almacenan en Google Cloud Storage, fuera del repositorio de GitHub.

Bucket: bank-churn-final

```text
bank-churn-final/
├── models/
│   ├── bank_churn_v1.onnx
│   └── bank_churn_v2.onnx
├── data/
│   └── test_data.csv
└── predictions/
    ├── predicciones_dev.txt
    └── predicciones_prod.txt
```

Esta separación permite gestionar los artefactos del modelo de manera independiente del código fuente.

### 11. Registro de predicciones

Cada predicción realizada desde la aplicación genera un registro en el archivo TXT correspondiente al ambiente. Los registros utilizan el formato JSON Lines, almacenando una predicción por línea.

Cada registro contiene:

- Fecha y hora en UTC.
- Ambiente de ejecución.
- Versión del modelo.
- Variables de entrada.
- Resultado de la predicción.
- Probabilidad estimada de abandono.

Los archivos de desarrollo y producción se mantienen separados para garantizar la trazabilidad de las predicciones.

### 12. Interfaz de usuario

La aplicación Bank Churn Analytics fue desarrollada mediante Streamlit y cuenta con dos secciones principales.

#### Nueva predicción

Permite ingresar las características de un cliente bancario y obtener:

- Clasificación de abandono o permanencia.
- Probabilidad estimada de abandono.
- Identificación del ambiente y versión del modelo.

#### Historial de predicciones

Permite consultar:

- Total de predicciones realizadas.
- Número de casos de abandono.
- Número de casos de permanencia.
- Gráfico de distribución de resultados.
- Historial de predicciones.
- Descarga del historial en formato CSV.

### 13. Actualización de una versión del modelo

El procedimiento para desplegar una nueva versión es el siguiente:

1. Entrenar y exportar el nuevo modelo en formato ONNX.
2. Almacenar el modelo en Google Cloud Storage.
3. Actualizar la referencia del modelo en model_config.json dentro de la rama dev.
4. Realizar un commit del cambio.
5. Verificar la ejecución automática del pipeline.
6. Validar el funcionamiento del nuevo modelo en DEV.
7. Crear un Pull Request desde dev hacia prod.
8. Integrar los cambios en la rama prod.
9. Verificar las pruebas y el despliegue automático en producción.
10. Confirmar la nueva versión desde la aplicación.

De esta manera, las nuevas versiones pueden validarse en desarrollo antes de ser promovidas a producción.

  
