from django.db import models
from django.contrib.auth.models import User
from .tesis import Tesis


class Comentario(models.Model):
    """Modelo para comentarios en tesis"""
    tesis = models.ForeignKey(Tesis, on_delete=models.CASCADE, related_name='comentarios')
    autor = models.ForeignKey(User, on_delete=models.CASCADE)
    texto = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Comentario"
        verbose_name_plural = "Comentarios"
        ordering = ['-fecha']
    
    def __str__(self):
        return f"Comentario de {self.autor.username} en {self.tesis.titulo}"