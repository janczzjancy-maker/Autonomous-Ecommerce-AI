
from backend.tools.approval_tool import create_approval_request


def main():

    print("Starting Human Approval Test...")

    result = create_approval_request(
        order_id=1,
        action="cancellation",
        reason="Customer requested order cancellation"
    )

    print("\nHuman Approval Result:")
    print(result)


if __name__ == "__main__":
    main()
