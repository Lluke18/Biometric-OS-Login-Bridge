import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from channels.sessions import SessionMiddlewareStack # <--- Importă asta!

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django_asgi_app = get_asgi_application()

import terminal.routing

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": SessionMiddlewareStack( # <--- Adaugă acest strat!
        AuthMiddlewareStack(
            URLRouter(
                terminal.routing.websocket_urlpatterns
            )
        )
    ),
})