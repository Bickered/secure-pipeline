terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {
  host = "npipe:////./pipe/docker_engine"
}

resource "docker_image" "app" {
  name         = "secure-pipeline-app:latest"
  keep_locally = true
}

resource "docker_container" "app" {
  name  = "secure-pipeline-app"
  image = docker_image.app.image_id

  ports {
    internal = 5000
    external = 5000
  }

  restart = "unless-stopped"
}
