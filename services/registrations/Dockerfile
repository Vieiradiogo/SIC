FROM node:22-bookworm-slim
WORKDIR /app
COPY package*.json ./
COPY services ./services
RUN npm ci --omit=dev --ignore-scripts
COPY shared ./shared
USER node
ENV PORT=3000 HOST=0.0.0.0
EXPOSE 3000
CMD ["node", "services/registrations/src/server.js"]
