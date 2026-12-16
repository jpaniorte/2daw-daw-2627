from django.conf import settings


class IpRealDetrasDeProxy:
    """Si DJANGO_BEHIND_PROXY=1, toma la IP del cliente de X-Forwarded-For.

    Usa la ÚLTIMA IP de la cabecera: la que ha añadido nuestro Nginx. Las anteriores
    las puede haber escrito cualquiera. Sin la variable, la cabecera se ignora.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        if settings.DETRAS_DE_PROXY and xff:
            request.META["REMOTE_ADDR"] = xff.split(",")[-1].strip()
        return self.get_response(request)
