# HTML templates: quick guide

These files use Django Template Language. The browser receives normal HTML after Django fills in the values.

## The three common Django tags

- `{{ value }}` prints a value, for example `{{ laptop.name }}`.
- `{% if condition %} ... {% else %} ... {% endif %}` shows one part when a condition is true.
- `{% for item in items %} ... {% endfor %}` repeats the HTML for each item in a list.

`{% extends 'base.html' %}` reuses the shared page layout. `{% include '...' %}` reuses a small piece of HTML, such as a laptop card. Forms that change data include `{% csrf_token %}` for Django's form protection.

## Where to look

- `base.html` — shared header, navigation, footer and page layout.
- `market/` — home, laptop finder, browse, compare, details, wishlist, used listings and repair pages.
- `market/_laptop_card.html` — reusable laptop card. The underscore means it is a piece included by other templates.
- `registration/` — login and signup pages; `_fields.html` draws the form fields once for both pages.

The templates only decide which content to show. `static/app.css`, `static/theme.css` and `static/project.css` control appearance; `static/app.js` handles browser interactions. Keep existing class names and form field names when editing so the current styling and Django views continue to work.
