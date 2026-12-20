FROM ghcr.io/ansible/community-ansible-dev-tools:latest
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/
COPY --from=ghcr.io/github/github-mcp-server:latest /server/github-mcp-server /usr/local/bin/
RUN dnf upgrade -y libzstd && dnf install -y zstd nodejs-npm gh && dnf clean all
