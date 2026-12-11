from rest_framework.routers import DefaultRouter

from .views import QuadroViewSet, TarefaViewSet, UsuarioViewSet

router = DefaultRouter()
router.register("tarefas", TarefaViewSet, basename="tarefa")
router.register("quadros", QuadroViewSet, basename="quadro")
router.register("usuarios", UsuarioViewSet, basename="usuario")

urlpatterns = router.urls
