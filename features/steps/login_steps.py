from behave import given, then, when


@given("I am on the login page")
def step_login_page(context):
    context.response = context.client.get("/login")
    assert context.response.status_code == 200


@given('I log in as "{username}" with password "{password}"')
@when('I log in as "{username}" with password "{password}"')
def step_log_in(context, username, password):
    context.response = context.client.post(
        "/login", data={"username": username, "password": password}, follow_redirects=True
    )


@when('I open "{path}"')
def step_open(context, path):
    context.response = context.client.get(path, follow_redirects=True)


@then('I see "{text}"')
def step_see(context, text):
    page = context.response.get_data(as_text=True)
    assert text in page, page[:500]
