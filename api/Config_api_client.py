import os
import requests
from datetime import datetime
from dotenv import load_dotenv


class AuthClient:

    TOKEN_URL = "https://ushc.api.capillarytech.com/v3/oauth/token/generate"

    def __init__(self, key: str, secret: str):
        self.key    = key
        self.secret = secret

    def generate_token(self) -> str:

        payload  = {"key": self.key, "secret": self.secret}
        response = requests.post(
            self.TOKEN_URL,
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        token = data.get("data", {}).get("accessToken")
        if not token:
            raise KeyError(
                f"Could not locate token in response. Response body: {data}"
            )

        print("Token generated successfully.")
        return token


class HealthcareConfigAPIClient:

    BASE_URL = "https://ushc.api.capillarytech.com/avengers-core-runtime/healthcare-config-automation/healthcare-config/v1"

    def __init__(self, oauth_token: str, org_id: str):

        self.oauth_token = oauth_token
        self.org_id      = org_id
        self.session     = requests.Session()
        self.session.headers.update({
            "accept":                  "*/*",
            "x-cap-api-oauth-token":   self.oauth_token,
            "x-cap-ext-orgid-parent":  str(self.org_id),
        })

    @classmethod
    def from_credentials(cls, key: str, secret: str, org_id: str) -> "HealthcareConfigAPIClient":

        auth  = AuthClient(key=key, secret=secret)
        token = auth.generate_token()
        return cls(oauth_token=token, org_id=org_id)

    def get_config_extract(
        self,
        client_id:       str,
        plan_start_date: str,
        response_type:   str = "excel",
    ) -> requests.Response:
        url    = f"{self.BASE_URL}/config/extract"
        params = {
            "clientId":       client_id,
            "responseType":   response_type,
            "planStartDate":  plan_start_date,
        }

        response = self.session.get(url, params=params, timeout=60)
        response.raise_for_status()
        return response

    def download_config_extract(
        self,
        client_id:       str,
        plan_start_date: str,
        save_dir:        str = None,
        filename:        str = None,
    ) -> str:
       
        if save_dir is None:
            save_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "Extract",
            )
        os.makedirs(save_dir, exist_ok=True)

        if filename is None:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            filename  = f"config_extract_{client_id}_{timestamp}.xlsx"

        response  = self.get_config_extract(client_id, plan_start_date)
        file_path = os.path.join(save_dir, filename)

        with open(file_path, "wb") as f:
            f.write(response.content)

        print(f"Config extract saved to: {file_path}")
        return file_path


if __name__ == "__main__":
    load_dotenv()

    API_KEY          = os.getenv("CAP_API_KEY")
    API_SECRET       = os.getenv("CAP_API_SECRET")
    ORG_ID           = os.getenv("CAP_ORG_ID")
    PLAN_START_DATE  = os.getenv("CAP_PLAN_START_DATE")

    if not all([API_KEY, API_SECRET, ORG_ID, PLAN_START_DATE]):
        raise EnvironmentError(
            "Missing one or more required env vars: "
            "CAP_API_KEY, CAP_API_SECRET, CAP_ORG_ID, CAP_PLAN_START_DATE"
        )

    # Prompt for client ID
    CLIENT_ID = input("Enter Client ID: ").strip()
    if not CLIENT_ID:
        raise ValueError("Client ID cannot be empty.")

    client = HealthcareConfigAPIClient.from_credentials(
        key    = API_KEY,
        secret = API_SECRET,
        org_id = ORG_ID,
    )

    saved_path = client.download_config_extract(
        client_id       = CLIENT_ID,
        plan_start_date = PLAN_START_DATE,
    )
    print(f"Downloaded: {saved_path}")
