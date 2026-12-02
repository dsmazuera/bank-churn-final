
# Imagen base de Python
FROM python:3.11-slim

# Directorio de trabajo
WORKDIR /app

# Instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar los archivos de la aplicación
COPY app.py .
COPY predict.py .
COPY storage.py .

# Copiar la configuración visual de Streamlit
COPY .streamlit/ .streamlit/

# Copiar el modelo descargado desde Google Cloud
COPY model.onnx .

# Configurar el puerto de la aplicación
ENV PORT=8080

EXPOSE 8080

# Ejecutar la aplicación Streamlit
CMD ["sh", "-c", "streamlit run app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless=true"]
