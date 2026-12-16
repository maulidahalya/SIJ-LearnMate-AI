MIN_LEVEL = 1
MAX_LEVEL = 3

CORRECT_THRESHOLD = 3
WRONG_THRESHOLD = 2


# Memperbarui tingkat kesulitan
def update_level(level, correct_streak, wrong_streak):

    if correct_streak >= CORRECT_THRESHOLD:

        level = min(level + 1, MAX_LEVEL)

        correct_streak = 0
        wrong_streak = 0

    elif wrong_streak >= WRONG_THRESHOLD:

        level = max(level - 1, MIN_LEVEL)

        correct_streak = 0
        wrong_streak = 0

    return level, correct_streak, wrong_streak


# Mengolah performa jawaban siswa
def process_performance(
    level,
    correct_streak,
    wrong_streak,
    is_correct
):

    if is_correct:
        correct_streak += 1
        wrong_streak = 0

    else:
        wrong_streak += 1
        correct_streak = 0

    return update_level(
        level,
        correct_streak,
        wrong_streak
    )


# Menampilkan nama tingkat kesulitan
def get_level_name(level):

    levels = {
        1: "Mudah",
        2: "Sedang",
        3: "Sulit"
    }

    return levels.get(level, "Tidak diketahui")


# Memberikan informasi perubahan level
def get_level_feedback(old_level, new_level):

    if new_level > old_level:

        return (
            "Hebat! Tingkat kesulitan naik menjadi "
            + get_level_name(new_level)
        )

    elif new_level < old_level:

        return (
            "Kita turunkan tingkat kesulitan menjadi "
            + get_level_name(new_level)
        )

    return (
        "Tingkat kesulitan tetap "
        + get_level_name(new_level)
    )