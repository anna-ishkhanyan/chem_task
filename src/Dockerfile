FROM continuumio/miniconda3

WORKDIR /app

# Copy environment.yml and create the conda environment
COPY app/environment.yml /tmp/environment.yml
RUN conda update -n base -c defaults conda -y
RUN conda env update -f /tmp/environment.yml && conda clean -afy

# Copy your app code
COPY ./app /app/app
COPY requirements.txt /app/requirements.txt

# Install pip packages
RUN pip install --no-cache-dir -r /app/requirements.txt

# Make sure conda environment is activated for all subsequent commands
SHELL ["conda", "run", "-n", "chemapp", "/bin/bash", "-c"]

EXPOSE 8000

# Run Uvicorn inside the conda environment
CMD ["conda", "run", "-n", "chemapp", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
