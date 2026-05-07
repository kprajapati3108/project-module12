#!/bin/bash
sudo apt update -y
sudo apt install -y nginx
sudo systemctl enable nginx
sudo systemctl start nginx

echo "Module 12 web server is running" | sudo tee /var/www/html/index.html
