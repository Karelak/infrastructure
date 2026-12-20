FROM ghcr.io/ansible/community-ansible-dev-tools:latest
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/
COPY --from=ghcr.io/github/github-mcp-server:latest /server/github-mcp-server /usr/local/bin/
COPY --from=docker.io/library/node:lts-slim /usr/local/bin/node /usr/local/bin/
COPY --from=docker.io/library/node:lts-slim /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
 && dnf install -y gh && dnf clean all
