FROM node:26-slim
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY index.html vite.config.js ./
COPY src ./src
RUN npm run build
EXPOSE 5173
# vite preview sirve la interfaz compilada y reenvía /api al backend
# (vite.config.js). El sistema se usa en el equipo de un solo usuario (4.4.7).
CMD ["npx", "vite", "preview", "--host", "0.0.0.0", "--port", "5173"]
