import random

TOPICS = [
    "Linear Equations",
    "Inequalities",
    "Exponents and Powers",
    "Polynomials and Factoring",
    "Quadratic Equations",
    "Functions and Graphs",
]


def answer_question(skill, slip, guess):
    knows = random.random() < skill

    if knows:
        correct = random.random() < (1 - slip)
    else:
        correct = random.random() < guess

    return correct


def answer_time(typical_seconds):
    seconds = random.gauss(typical_seconds, typical_seconds * 0.25)
    return max(1.0, seconds)


WEAK_IN_QUADRATICS_AND_FACTORING = {
    "Linear Equations": 0.90,
    "Inequalities": 0.90,
    "Exponents and Powers": 0.88,
    "Polynomials and Factoring": 0.30,
    "Quadratic Equations": 0.25,
    "Functions and Graphs": 0.90,
}

STRONG_IN_EVERYTHING = {
    "Linear Equations": 0.90,
    "Inequalities": 0.90,
    "Exponents and Powers": 0.88,
    "Polynomials and Factoring": 0.90,
    "Quadratic Equations": 0.92,
    "Functions and Graphs": 0.90,
}


class VirtualStudent:
    def __init__(self, skills, typical_seconds, slip=0.10, guess=0.25):
        self.skills = skills
        self.typical_seconds = typical_seconds
        self.slip = slip
        self.guess = guess

    def answer(self, topic, correct_option="A"):
        skill = self.skills[topic]
        correct = answer_question(skill, self.slip, self.guess)
        seconds = answer_time(self.typical_seconds)

        if correct:
            selected_option = correct_option
        else:
            wrong_options = [o for o in "ABCD" if o != correct_option]
            selected_option = random.choice(wrong_options)

        return correct, seconds, selected_option


PRESET_NAMES = [
    "Strong in everything",
    "Weak in Quadratics and Factoring",
    "Fast guesser",
    "Slow but accurate",
]


def make_student(preset_name):
    if preset_name == "Strong in everything":
        return VirtualStudent(STRONG_IN_EVERYTHING, typical_seconds=45)

    if preset_name == "Weak in Quadratics and Factoring":
        return VirtualStudent(WEAK_IN_QUADRATICS_AND_FACTORING, typical_seconds=45)

    if preset_name == "Fast guesser":
        skills = {topic: 0.10 for topic in TOPICS}
        return VirtualStudent(skills, typical_seconds=2)

    if preset_name == "Slow but accurate":
        skills = {topic: 0.85 for topic in TOPICS}
        return VirtualStudent(skills, typical_seconds=90)

    raise ValueError("Unknown preset: " + preset_name)