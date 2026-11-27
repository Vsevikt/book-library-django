from accounts.models import ReaderProfile, UserAccount


def get_reader_context(reader_guid):
    reader = (
        ReaderProfile.objects
        .select_related("user", "user__account")
        .filter(
            user__account__guid=reader_guid,
            user__account__role=UserAccount.Role.READER,
        )
        .first()
    )

    if not reader:
        return {
            "reader": None,
            "error": "Reader not found",
            "loans": [],
            "active_loans": [],
            "total_fines": 0,
        }

    loans = list(
        reader.loans_v2
        .select_related("book")
        .order_by("-date_taken")
    )

    active_loans = [
        loan for loan in loans
        if loan.date_returned is None
    ]

    return {
        "reader": reader,
        "error": None,
        "loans": loans,
        "active_loans": active_loans,
        "total_fines": sum(
            (loan.fine_amount for loan in loans),
            start=0,
        ),
    }