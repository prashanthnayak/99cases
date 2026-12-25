from fasthtml.common import *
from starlette.responses import RedirectResponse, Response

_FAVICON_BYTES = (
    b"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
    b"<rect width='32' height='32' rx='8' fill='#1c1917'/>"
    b"<text x='16' y='21.5' text-anchor='middle' font-family='system-ui,sans-serif' "
    b"font-size='14' font-weight='700' fill='#faf9f7'>99</text>"
    b"</svg>"
)


def register(rt):
    @rt("/favicon.ico")
    def favicon():
        return Response(content=_FAVICON_BYTES, media_type="image/svg+xml")

    @rt("/hx_empty")
    def hx_empty():
        return Div(cls="hidden", aria_hidden="true")

    @rt("/")
    def index():
        return RedirectResponse("/login")
