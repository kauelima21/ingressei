from source.core.view import View


def handler(event, _):
    if event["triggerSource"] == "CustomMessage_SignUp":
        confirmation_code = event["request"]["codeParameter"]
        first_name = event["request"]["userAttributes"]["custom:first_name"]

        html_body = View().render("email/confirm.html", {
            "confirmation_code": confirmation_code,
            "first_name": first_name
        })

        event["response"]["emailSubject"] = "Falta pouco! Confirme seu email"
        event["response"]["emailMessage"] = html_body

    return event
