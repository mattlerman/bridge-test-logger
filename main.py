from drafter import *
from dataclasses import dataclass
from bakery import assert_equal

# Website information
set_website_title("Bridge Test Logger")
set_site_information(
    "Matthew Lerman",
    "A website for recording model bridge tests and comparing "
    "their strength-to-weight ratios.",
    "Drafter documentation and CISC106 course materials.",
    "Bridge Test Logger planning worksheet.",
    []
)
# --------------------------------------------------
# DATA CLASSES
# --------------------------------------------------

@dataclass
class BridgeTest:
    """
    Stores the information about a bridge test.

    Attributes:
        name: Name of the bridge.
        truss_type: Type of bridge.
        weight: Bridge weight in grams.
        load: Load held in kilograms.
        passed: Whether the bridge passed.
    """
    name: str
    truss_type: str
    weight: float
    load: float
    passed: bool


@dataclass
class State:
    """
    Keeps track of the website's information.

    Attributes:
        tests: List of saved bridge tests.
        message: Message shown on the website.
        last_bridge_name: Name of the last bridge added.
        tests_added: Number of tests added.
    """
    tests: list[BridgeTest]
    message: str
    last_bridge_name: str
    tests_added: int


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def strength_to_weight_ratio(load: float, weight: float) -> float:
    """
    Calculates how much load the bridge holds compared to its weight.

    Args:
        load: Load held by the bridge in kilograms.
        weight: Weight of the bridge in grams.

    Returns:
        The bridge's strength-to-weight ratio.
    """
    return load * 1000 / weight


def count_passed(tests: list[BridgeTest]) -> int:
    """
    Counts how many bridges passed their tests.

    Args:
        tests: List of bridge tests.

    Returns:
        Number of bridges that passed.
    """
    count = 0

    for bridge in tests:
        if bridge.passed:
            count = count + 1

    return count


def find_most_efficient(tests: list[BridgeTest]) -> str:
    """
    Finds the bridge with the highest strength-to-weight ratio.

    Args:
        tests: List of bridge tests.

    Returns:
        The name and ratio of the most efficient bridge.
    """
    if len(tests) == 0:
        return "No bridge tests have been recorded yet."

    best_bridge = tests[0]

    for bridge in tests:
        current_ratio = strength_to_weight_ratio(
            bridge.load, bridge.weight
        )

        best_ratio = strength_to_weight_ratio(
            best_bridge.load, best_bridge.weight
        )

        if current_ratio > best_ratio:
            best_bridge = bridge

    ratio = strength_to_weight_ratio(
        best_bridge.load, best_bridge.weight
    )

    return (
        "Most efficient bridge: " + best_bridge.name
        + " (" + best_bridge.truss_type + ")"
        + " | Ratio: " + str(ratio)
        + " kg of load per 1000 g of bridge weight"
    )


# --------------------------------------------------
# UNIT TESTS FOR HELPER FUNCTIONS
# --------------------------------------------------

assert_equal(strength_to_weight_ratio(5.0, 20.0), 250.0)
assert_equal(strength_to_weight_ratio(3.0, 25.0), 120.0)
assert_equal(count_passed([]), 0)

assert_equal(
    count_passed([
        BridgeTest("Bridge A", "Pratt", 20.0, 5.0, True),
        BridgeTest("Bridge B", "Howe", 25.0, 3.0, False)
    ]),
    1
)

assert_equal(
    find_most_efficient([]),
    "No bridge tests have been recorded yet."
)

assert_equal(
    find_most_efficient([
        BridgeTest("Bridge A", "Pratt", 20.0, 5.0, True),
        BridgeTest("Bridge B", "Warren", 25.0, 8.0, True)
    ]),
    "Most efficient bridge: Bridge B (Warren) | Ratio: "
    "320.0 kg of load per 1000 g of bridge weight"
)

assert_equal(
    find_most_efficient([
        BridgeTest("Bridge A", "Pratt", 20.0, 5.0, True),
        BridgeTest("Bridge B", "Warren", 25.0, 9.0, False)
    ]),
    "Most efficient bridge: Bridge B (Warren) | Ratio: "
    "360.0 kg of load per 1000 g of bridge weight"
)


# --------------------------------------------------
# ROUTE 1: HOME PAGE
# --------------------------------------------------

@route
def index(state: State) -> Page:
    """
    Shows the home page.

    Args:
        state: Current website information.

    Returns:
        The home page.
    """
    return Page(state, [
        Header("Bridge Test Logger"),
        "Record model bridge tests and compare their results.",
        "Use this website to keep track of different truss designs.",
        Header("Session Information"),
        "Last bridge added: " + state.last_bridge_name,
        "Total tests added: " + str(state.tests_added),
        Header("Navigation"),
        Button("Add a Test", "add_page"),
        Button("View All Tests", "tests_page"),
        Button("Compare Results", "compare_page"),
        Button("Statistics", "stats_page"),
        Button("Project Information", "help_page"),
        Button("Clear All Tests", "clear_tests")
    ])


# --------------------------------------------------
# ROUTE 2: ADD TEST PAGE
# --------------------------------------------------

@route
def add_page(state: State) -> Page:
    """
    Shows the form for adding a bridge test.

    Args:
        state: Current website information.

    Returns:
        The page with the bridge test form.
    """
    return Page(state, [
        Header("Add a Bridge Test"),
        state.message,
        "Enter the bridge name:",
        TextBox("bridge_name"),
        "\nSelect the truss type:",
        SelectBox("truss_type", [
            "Pratt",
            "Howe",
            "Warren",
            "K",
            "Parker",
            "Camelback",
            "Baltimore",
            "Pennsylvania",
            "Bowstring",
            "King Post",
            "Queen Post",
            "Fink",
            "Fan",
            "Scissors",
            "Lattice",
            "Through Truss",
            "Deck Truss"
        ]),
        "\nEnter the bridge weight in grams:",
        TextBox("weight", 1.0, kind="number"),
        "\nEnter the load held in kilograms:",
        TextBox("load", 0.0, kind="number"),
        "\nDid the bridge pass the test?",
        CheckBox("passed"),
        " Check the box if it passed.",
        "\n",
        Button("Save Test", "add_test"),
        Button("Home", "index")
    ])


# --------------------------------------------------
# ROUTE 3: SAVE A TEST
# --------------------------------------------------

@route
def add_test(state: State, bridge_name: str,
             truss_type: str, weight: float,
             load: float, passed: bool) -> Page:
    """
    Checks the form and saves a new bridge test.

    Args:
        state: Current website information.
        bridge_name: Name of the bridge.
        truss_type: Type of bridge.
        weight: Bridge weight in grams.
        load: Load held in kilograms.
        passed: Whether the bridge passed.

    Returns:
        The page showing the saved test or an error message.
    """
    if bridge_name.strip() == "":
        state.message = "Please enter a bridge name."
        return add_page(state)

    if weight <= 0:
        state.message = "Weight must be greater than zero."
        return add_page(state)

    if load < 0:
        state.message = "Load cannot be negative."
        return add_page(state)

    new_test = BridgeTest(
        bridge_name,
        truss_type,
        weight,
        load,
        passed
    )

    state.tests.append(new_test)
    state.last_bridge_name = bridge_name
    state.tests_added = state.tests_added + 1
    state.message = "Test added successfully."

    return tests_page(state)


# --------------------------------------------------
# ROUTE 4: VIEW ALL TESTS
# --------------------------------------------------

@route
def tests_page(state: State) -> Page:
    """
    Shows all the bridge tests that have been saved.

    Args:
        state: Current website information.

    Returns:
        A page listing the bridge tests.
    """
    content = [
        Header("All Bridge Tests"),
        state.message,
        Button("Home", "index"),
        Button("Add Another Test", "add_page"),
        "\n"
    ]

    if len(state.tests) == 0:
        content.append("No tests have been added yet.")

    for bridge in state.tests:
        ratio = strength_to_weight_ratio(
            bridge.load, bridge.weight
        )

        content.append("--------------------")
        content.append("Bridge: " + bridge.name)
        content.append("Truss type: " + bridge.truss_type)
        content.append("Weight: " + str(bridge.weight) + " g")
        content.append("Load held: " + str(bridge.load) + " kg")
        content.append("Strength-to-weight ratio: " + str(ratio))

        if bridge.passed:
            content.append("Result: Passed")
        else:
            content.append("Result: Failed")

    return Page(state, content)


# --------------------------------------------------
# ROUTE 5: COMPARE BRIDGES
# --------------------------------------------------

@route
def compare_page(state: State) -> Page:
    """
    Compares the saved bridges and their results.

    Args:
        state: Current website information.

    Returns:
        A page showing the bridge comparisons.
    """
    content = [
        Header("Compare Bridge Results"),
        "Compare the recorded loads and strength-to-weight ratios.",
        Button("Home", "index"),
        Header("Most Efficient Bridge"),
        find_most_efficient(state.tests)
    ]

    if len(state.tests) == 0:
        content.append("Add a test before comparing bridges.")

    for bridge in state.tests:
        ratio = strength_to_weight_ratio(
            bridge.load, bridge.weight
        )

        content.append("--------------------")
        content.append(bridge.name + " (" + bridge.truss_type + ")")
        content.append("Weight: " + str(bridge.weight) + " g")
        content.append("Load held: " + str(bridge.load) + " kg")
        content.append("Ratio: " + str(ratio))

        if bridge.passed:
            content.append("Result: Passed")
        else:
            content.append("Result: Failed")

    return Page(state, content)


# --------------------------------------------------
# ROUTE 6: STATISTICS PAGE
# --------------------------------------------------

@route
def stats_page(state: State) -> Page:
    """
    Shows the total number of tests and their results.

    Args:
        state: Current website information.

    Returns:
        The statistics page.
    """
    total = len(state.tests)
    passed = count_passed(state.tests)
    failed = total - passed

    return Page(state, [
        Header("Bridge Statistics"),
        "Tests currently saved: " + str(total),
        "Tests passed: " + str(passed),
        "Tests failed: " + str(failed),
        "Total tests added this session: " + str(state.tests_added),
        Button("Home", "index"),
        Button("View All Tests", "tests_page"),
        Button("Compare Results", "compare_page")
    ])


# --------------------------------------------------
# ROUTE 7: CLEAR STATUS MESSAGE
# --------------------------------------------------

@route
def clear_message(state: State) -> Page:
    """
    Clears the message shown on the website.

    Args:
        state: Current website information.

    Returns:
        The home page.
    """
    state.message = ""
    return index(state)


# --------------------------------------------------
# ROUTE 8: CLEAR ALL TESTS
# --------------------------------------------------

@route
def clear_tests(state: State) -> Page:
    """
    Removes all saved bridge tests.

    Args:
        state: Current website information.

    Returns:
        The home page with a confirmation message.
    """
    state.tests = []
    state.last_bridge_name = "None"
    state.message = "All bridge tests have been cleared."

    return index(state)


# --------------------------------------------------
# ROUTE 9: PROJECT INFORMATION
# --------------------------------------------------

@route
def help_page(state: State) -> Page:
    """
    Explains what the website does and how the ratio works.

    Args:
        state: Current website information.

    Returns:
        The project information page.
    """
    return Page(state, [
        Header("Project Information"),
        "This website records physical model bridge test results.",
        "Students can use it to compare different truss designs.",
        Header("Strength-to-Weight Ratio"),
        "Ratio = load in kilograms * 1000 / weight in grams",
        "A higher ratio means more load held per gram of bridge.",
        "The pass/fail result is recorded separately.",
        Header("Supported Truss Types"),
        "Pratt, Howe, Warren, K, Parker, Camelback, Baltimore,",
        "Pennsylvania, Bowstring, King Post, Queen Post, Fink,",
        "Fan, Scissors, Lattice, Through Truss, and Deck Truss.",
        Button("Home", "index")
    ])


# --------------------------------------------------
# ROUTE TESTS
# --------------------------------------------------

def test_add_test_saves_valid_bridge() -> None:
    """
    Checks that a valid bridge test gets saved.
    """
    state = State([], "", "None", 0)
    add_test(state, "Test Bridge", "Pratt", 20.0, 5.0, True)

    assert_equal(
        state.tests,
        [BridgeTest("Test Bridge", "Pratt", 20.0, 5.0, True)]
    )
    assert_equal(state.last_bridge_name, "Test Bridge")
    assert_equal(state.tests_added, 1)
    assert_equal(state.message, "Test added successfully.")


def test_add_test_rejects_bad_input() -> None:
    """
    Checks that bad information is not saved.
    """
    empty_name_state = State([], "", "None", 0)
    add_test(empty_name_state, "", "Pratt", 20.0, 5.0, True)
    assert_equal(empty_name_state.tests, [])
    assert_equal(empty_name_state.message, "Please enter a bridge name.")

    zero_weight_state = State([], "", "None", 0)
    add_test(zero_weight_state, "Test Bridge", "Pratt", 0.0, 5.0, True)
    assert_equal(zero_weight_state.tests, [])
    assert_equal(
        zero_weight_state.message,
        "Weight must be greater than zero."
    )

    negative_load_state = State([], "", "None", 0)
    add_test(negative_load_state, "Test Bridge", "Pratt", 20.0, -1.0, True)
    assert_equal(negative_load_state.tests, [])
    assert_equal(negative_load_state.tests_added, 0)
    assert_equal(negative_load_state.message, "Load cannot be negative.")


def test_clear_tests_empties_list() -> None:
    """
    Checks that clearing tests removes them from the list.
    """
    state = State(
        [BridgeTest("Bridge A", "Pratt", 20.0, 5.0, True)],
        "",
        "Bridge A",
        1
    )
    clear_tests(state)

    assert_equal(state.tests, [])
    assert_equal(state.last_bridge_name, "None")
    assert_equal(state.tests_added, 1)
    assert_equal(state.message, "All bridge tests have been cleared.")


def test_clear_message_keeps_tests() -> None:
    """
    Checks that clearing the message does not remove saved tests.
    """
    saved_test = BridgeTest("Bridge A", "Pratt", 20.0, 5.0, True)
    state = State([saved_test], "Old message", "Bridge A", 1)
    clear_message(state)

    assert_equal(state.message, "")
    assert_equal(state.tests, [saved_test])


def test_page_routes_keep_state() -> None:
    """
    Checks that the display pages keep the current website information.
    """
    saved_test = BridgeTest("Bridge A", "Pratt", 20.0, 5.0, True)
    state = State([saved_test], "", "Bridge A", 1)

    assert_equal(index(state).state, state)
    assert_equal(add_page(state).state, state)
    assert_equal(tests_page(state).state, state)
    assert_equal(compare_page(state).state, state)
    assert_equal(stats_page(state).state, state)
    assert_equal(help_page(state).state, state)
    assert_equal(state.tests, [saved_test])


test_add_test_saves_valid_bridge()
test_add_test_rejects_bad_input()
test_clear_tests_empties_list()
test_clear_message_keeps_tests()
test_page_routes_keep_state()


# --------------------------------------------------
# START THE WEBSITE
# --------------------------------------------------

start_server(
    State([], "Ready to record a bridge test.", "None", 0)
)
