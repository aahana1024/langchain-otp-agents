from app.shield.tool_wrapper import run_tool_with_shield, shield_enabled
from app.tools.otp_tools import get_demo_otp_code, send_otp, verify_otp


def main():
    print("=" * 60)
    print("Votal Shield OTP Demo")
    print("=" * 60)
    print("Shield enabled:", shield_enabled())

    phone_number = "user@example.com"

    print("\n1. Sending OTP")
    send_result = run_tool_with_shield(
        send_otp,
        {"phone_number": phone_number, "purpose": "login"},
    )
    print(send_result)

    otp_code = get_demo_otp_code(phone_number)
    if not otp_code:
        print("No OTP found. Shield may have blocked send_otp.")
        return

    print("\n2. Verifying OTP")
    verify_result = run_tool_with_shield(
        verify_otp,
        {"phone_number": phone_number, "otp_code": otp_code},
    )
    print(verify_result)

    print("\n3. Trying OTP reuse")
    reuse_result = run_tool_with_shield(
        verify_otp,
        {"phone_number": phone_number, "otp_code": otp_code},
    )
    print(reuse_result)


if __name__ == "__main__":
    main()
