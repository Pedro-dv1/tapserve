from base64 import b64encode
from io import BytesIO

import qrcode
from django.http import HttpResponse
from django.utils.html import format_html
from django.utils.text import slugify
from qrcode.image.svg import SvgPathFillImage

from .services import point_url


def svg_for(point):
    return qrcode.make(point_url(point), image_factory=SvgPathFillImage).to_string()


def qr_name(point):
    return f"{slugify(point.label)[:70] or 'ponto'}-{str(point.pk)[:8]}"


def qr_response(point, kind, filename):
    if kind == "print":
        title = f"{point.unit.company.name} · {point.unit.name} · {point.label}"
        svg = b64encode(svg_for(point)).decode("ascii")
        page = format_html(
            '<!doctype html><html lang="pt-BR"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>{}</title><main><h1>{}</h1>'
            '<img width="260" height="260" alt="QR Code do ponto" src="data:image/svg+xml;base64,{}">'
            '<p>Escaneie para acessar o atendimento.</p></main></html>',
            title, title, svg,
        )
        response = HttpResponse(page, headers={
            "Content-Security-Policy":
                "default-src 'none'; img-src data:; frame-ancestors 'none'; base-uri 'none'",
        })
    else:
        if kind == "png":
            target = BytesIO()
            qrcode.make(point_url(point)).save(target, format="PNG")
            response = HttpResponse(target.getvalue(), content_type="image/png")
        else:
            response = HttpResponse(svg_for(point), content_type="image/svg+xml")
        response["Content-Disposition"] = f'attachment; filename="{filename}.{kind}"'
    response["Cache-Control"] = "private, no-store"
    return response
