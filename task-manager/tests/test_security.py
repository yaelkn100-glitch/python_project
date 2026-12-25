# בדיקות של הטוקן JWT

# בודקים שטוקן תקין נקרא נכון,
# ושטוקן מזויף, ששונה, או שפג תוקפו נדחה

from datetime import datetime, timedelta, timezone

import jwt

from app.core.security import create_token, verify_token, SECRET_KEY, ALGORITHM


# טוקן שנוצר עכשיו נקרא בחזרה עם אותם פרטים
def test_create_and_verify_token():
    token = create_token({"sub": "1", "role": "admin"})
    payload = verify_token(token)
    assert payload["sub"] == "1"
    assert payload["role"] == "admin"


# טוקן מזויף נדחה
def test_fake_token():
    assert verify_token("this.is.fake") is None


# טוקן ששינו בו תו אחד נדחה, כי החתימה כבר לא מתאימה
def test_changed_token():
    token = create_token({"sub": "1", "role": "admin"})
    assert verify_token(token + "x") is None


# טוקן שפג תוקפו נדחה
def test_expired_token():
    old_time = datetime.now(timezone.utc) - timedelta(minutes=5)
    token = jwt.encode({"sub": "1", "role": "admin", "exp": old_time}, SECRET_KEY, algorithm=ALGORITHM)
    assert verify_token(token) is None