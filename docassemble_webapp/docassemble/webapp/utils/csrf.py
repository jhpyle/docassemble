"""CSRF protection for GET requests that have side effects.

Flask-WTF checks the CSRF token of every POST request that is not
exempt, but it never checks GET requests. A view that does something
significant in response to a URL should call action_confirmed() first
and return confirm_action_page() if the result is False.
"""
from flask import make_response, render_template, request
from flask_wtf.csrf import generate_csrf, validate_csrf
from wtforms import ValidationError
from docassemble.base.language.words import word
from docassemble.webapp.utils.hooks import url_for

LINK_TOKEN_ARG = 'csrf_link'
LINK_TOKEN_TIME_LIMIT = 3600


def _token_key(endpoint):
    # Not the key that Flask-WTF uses for forms, so that a token that
    # leaks from a URL cannot be used to submit a form. It is specific to
    # the endpoint so that it cannot be used for a different action.
    return LINK_TOKEN_ARG + ':' + endpoint


def confirmed_url_for(endpoint, **kwargs):
    """Return a URL that the current session can visit without being asked to confirm.

    Use this only for redirecting. For links, use a form that POSTs.
    """
    kwargs[LINK_TOKEN_ARG] = generate_csrf(token_key=_token_key(endpoint))
    return url_for(endpoint, **kwargs)


def action_confirmed():
    """Return True if the request could not have been forged by another site.

    This must not be used in a view that is decorated with @csrf.exempt,
    because it relies on CSRFProtect having validated POST requests.
    """
    if request.method == 'POST':
        return True
    try:
        validate_csrf(request.args.get(LINK_TOKEN_ARG), time_limit=LINK_TOKEN_TIME_LIMIT, token_key=_token_key(request.endpoint))
    except ValidationError:
        return False
    return True


def confirm_action_page(description, method='POST'):
    """Return a page asking the user to confirm the action in the current URL.

    The method should be 'GET' if the view only performs the action in
    response to a GET request.
    """
    if method == 'GET':
        hidden_fields = [(key, val) for key, val in request.args.items(multi=True) if key != LINK_TOKEN_ARG]
        hidden_fields.append((LINK_TOKEN_ARG, generate_csrf(token_key=_token_key(request.endpoint))))
    else:
        hidden_fields = [('csrf_token', generate_csrf())]
    response = make_response(render_template('base_templates/confirm_action.html', version_warning=None, bodyclass='daadminbody', tab_title=word('Please confirm'), page_title=word('Please confirm'), description=description, method=method, hidden_fields=hidden_fields), 200)
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    return response
