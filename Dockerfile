## Dockerfile for Hospital Communication System with Charm ABE
## Build on Ubuntu 18.04 and install Charm dependencies (GMP, PBC)

FROM ubuntu:18.04

ENV DEBIAN_FRONTEND=noninteractive

# System dependencies (Python 2.7 toolchain + build tools)
RUN apt-get update && apt-get install -y \
    software-properties-common \
    python \
    python-dev \
    python-pip \
    build-essential \
    libgmp-dev \
    libssl1.0-dev \
    libffi-dev \
    pkg-config \
    m4 \
    flex \
    bison \
    git \
    && rm -rf /var/lib/apt/lists/*

# Enable universe repository and install PBC (pairing library)
# Build and install PBC (pairing library) from source (libpbc-dev not available on some arches)
RUN apt-get update && apt-get install -y \
    wget \
    ca-certificates \
    autoconf \
    automake \
    libtool \
    && rm -rf /var/lib/apt/lists/* \
    && wget -O /tmp/pbc.tar.gz https://crypto.stanford.edu/pbc/files/pbc-0.5.14.tar.gz \
    && cd /tmp && tar xzf pbc.tar.gz \
    && cd /tmp/pbc-0.5.14 \
    && ./configure --with-gmp \
    && make -j"$(nproc)" \
    && make install \
    && ldconfig \
    && rm -rf /tmp/pbc-0.5.14 /tmp/pbc.tar.gz

# Upgrade pip and prepare Python build helpers for py2
RUN python -m pip install --no-cache-dir --upgrade pip setuptools wheel

# Install Charm-Crypto (will compile using GMP + PBC)
RUN pip install --no-cache-dir charm-crypto==0.43

WORKDIR /app
COPY . /app

# Ensure `python` points to Python 2 inside the image
RUN rm -f /usr/bin/python && ln -s /usr/bin/python2.7 /usr/bin/python || true

# Make abe_library importable as a package for the sample and app
ENV PYTHONPATH=/app/abe_library:$PYTHONPATH

# Install Flask (py2) for ABE microservice
RUN pip install --no-cache-dir flask==1.1.4

# Default command: run ABE microservice
EXPOSE 8080
CMD ["python", "abe_service/app.py"]


