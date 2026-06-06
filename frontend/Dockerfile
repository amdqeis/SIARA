# Stage 1: Build
FROM node:20-alpine AS build

# Set working directory
WORKDIR /app

# Copy package.json dan lock file
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy semua source code
COPY . .

# Build Vue untuk production
RUN npm run build

# Stage 2: Serve with Nginx
FROM nginx:alpine

# Copy hasil build dari stage sebelumnya ke Nginx html folder
COPY --from=build /app/dist /usr/share/nginx/html

# Copy custom Nginx config jika ada
# COPY nginx.conf /etc/nginx/conf.d/default.conf

# Expose port 80
EXPOSE 80

# Jalankan Nginx
CMD ["nginx", "-g", "daemon off;"]