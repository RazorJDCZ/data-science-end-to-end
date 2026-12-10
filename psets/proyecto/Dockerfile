FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY ingesta/ ./ingesta/
COPY calidad/limpiar.py ./calidad/limpiar.py
COPY warehouse/construir_warehouse.py ./warehouse/construir_warehouse.py
CMD ["python", "ingesta/ingestar.py", "--entrada", "/entrada/obt_emergencias_muestra_6_meses.csv"]
