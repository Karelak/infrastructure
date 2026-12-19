FROM ghcr.io/ansible/community-ansible-dev-tools:latest

RUN dnf upgrade -y libzstd && dnf install -y zstd && dnf clean all

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/
