"""
ModMyRide - BMW Performance Calculator

A website that lets a BMW owner enter their car's stock numbers
(horsepower, weight, 0-60 time, top speed), pick modifications,
and see an estimate of how those mods change the car's performance.

The estimates use two simple ideas:
  * 0-60 time scales with the weight-to-power ratio (pounds per horsepower).
  * Top speed scales with the cube root of horsepower, because the power
    needed to push through air drag grows with speed cubed.
These are rough estimates, not actual results.

Tuning rules used by the site:
  * Only one tune can be installed at a time, so the tune is picked
    from a drop-down (SelectBox).
  * A Stage 2 tune is calibrated for a downpipe, so it requires one.
  * A downpipe only makes half its power without a tune, because the
    car's computer is not calibrated to use the extra exhaust flow.

Changes made after user testing:
  * The modification page is split into three steps. The parts are put
    into small groups (air going in, air going out, ignition) and each
    one says what it does so the page is less confusing.
  * The two tune checkboxes were changed to one drop-down so only one
    tune can be picked.
  * Three new mods were added (charge pipe, intercooler, light wheels).
  * The home page shows the steps for how to use the site, the input page
    says decimals are fine, and the site now has colors and fonts
    (see style_website).
"""
from dataclasses import dataclass
from drafter import *
from bakery import assert_equal


@dataclass
class Modification:
    """
    One upgrade that can be added onto the car.
    The category tells the site where the mod goes on the modification
    page.
    """
    name: str
    hp_gain: int
    weight_change: int
    selected: bool
    category: str
    description: str


@dataclass
class State:
    """Everything the website needs to remember between pages."""
    car_hp: int
    car_weight: int
    car_accel: float
    car_top: int
    selected_mods: list[Modification]
    mod_hp: int
    mod_hp_gain: int
    mod_weight: int
    mod_accel: float
    mod_top: int
    error_message: str

# Helper functions

def make_default_mods() -> list[Modification]:
    """Return a fresh list of the BMW modifications the site offers."""
    return [
        Modification("Stage 1 Tune", 60, 0, False, "Tune",
                     "Reprograms the engine computer for more boost. "
                     "Works on a stock car."),
        Modification("Stage 2 Tune", 100, 0, False, "Tune",
                     "A stronger program that makes more power. "
                     "Requires a downpipe."),
        Modification("Cold Air Intake", 10, -5, False, "Intake",
                     "Lets the engine breathe in cooler, denser air."),
        Modification("Charge Pipe", 10, -3, False, "Intake",
                     "A stronger pipe that carries boosted air into the "
                     "engine."),
        Modification("Upgraded Intercooler", 15, 10, False, "Intake",
                     "Cools the boosted air so the engine makes more "
                     "power. Adds a little weight."),
        Modification("Downpipe", 25, -10, False, "Exhaust",
                     "Replaces the restrictive pipe after the turbo. "
                     "Only makes full power with a tune."),
        Modification("Exhaust", 15, -20, False, "Exhaust",
                     "Lets exhaust gases leave the engine more freely."),
        Modification("Spark Plugs", 5, 0, False, "Ignition",
                     "Colder plugs that handle the extra boost from a "
                     "tune."),
        Modification("Lightweight Wheels", 0, -40, False, "Weight",
                     "Lighter wheels cut weight and help the car "
                     "accelerate."),
        Modification("Weight Reduction", 0, -100, False, "Weight",
                     "Removes extra parts such as the spare tire and "
                     "sound deadening."),
    ]


def make_starting_state() -> State:
    """Return a blank State with no car entered and no mods selected."""
    return State(0, 0, 0.0, 0, make_default_mods(), 0, 0, 0, 0.0, 0, "")


def make_field_name(mod_name: str) -> str:
    """Turn a modification name into the name used for its CheckBox."""
    return mod_name.lower().replace(" ", "_")

assert_equal(make_field_name("Cold Air Intake"), "cold_air_intake")
assert_equal(make_field_name("Upgraded Intercooler"), "upgraded_intercooler")
assert_equal(make_field_name("Exhaust"), "exhaust")


def is_positive_number(text: str) -> bool:
    """
    Check that the text is a nonzero and positive number
    (decimals allowed).
    """
    digits_only = text.strip().replace(".", "", 1)
    if not digits_only.isdigit():
        return False
    return float(text) > 0

assert_equal(is_positive_number("400"), True)
assert_equal(is_positive_number("4.2"), True)
assert_equal(is_positive_number("100.0"), True)
assert_equal(is_positive_number("0"), False)
assert_equal(is_positive_number("-5"), False)
assert_equal(is_positive_number("fast"), False)
assert_equal(is_positive_number(""), False)


def is_mod_selected(mods: list[Modification], mod_name: str) -> bool:
    """Check whether the modification with the given name is selected."""
    for mod in mods:
        if mod.name == mod_name:
            return mod.selected
    return False

assert_equal(is_mod_selected(make_default_mods(), "Stage 1 Tune"), False)
assert_equal(is_mod_selected(
    [Modification("Stage 1 Tune", 60, 0, True, "Tune", "")],
    "Stage 1 Tune"), True)
assert_equal(is_mod_selected(
    [Modification("Exhaust", 15, -20, True, "Bolt-On", "")],
    "Downpipe"), False)


def mods_in_category(mods: list[Modification],
                     category: str) -> list[Modification]:
    """Go through the mods and return only the ones in the given category."""
    matches = []
    for mod in mods:
        if mod.category == category:
            matches.append(mod)
    return matches

assert_equal(len(mods_in_category(make_default_mods(), "Tune")), 2)
assert_equal(len(mods_in_category(make_default_mods(), "Intake")), 3)
assert_equal(len(mods_in_category(make_default_mods(), "Exhaust")), 2)
assert_equal(len(mods_in_category(make_default_mods(), "Ignition")), 1)
assert_equal(len(mods_in_category(make_default_mods(), "Weight")), 2)
assert_equal(mods_in_category(make_default_mods(), "Paint"), [])


def tune_options(mods: list[Modification]) -> list[str]:
    """
    Make the list of choices for the tune drop down.
    No Tune is always the default choice.
    """
    options = ["No Tune"]
    for mod in mods_in_category(mods, "Tune"):
        options.append(mod.name)
    return options

assert_equal(tune_options(make_default_mods()),
             ["No Tune", "Stage 1 Tune", "Stage 2 Tune"])


def current_tune(mods: list[Modification]) -> str:
    """Find which tune is selected. If there isn't one, return "No Tune"."""
    for mod in mods_in_category(mods, "Tune"):
        if mod.selected:
            return mod.name
    return "No Tune"

assert_equal(current_tune(make_default_mods()), "No Tune")
assert_equal(current_tune(
    [Modification("Stage 2 Tune", 100, 0, True, "Tune", "")]),
    "Stage 2 Tune")


def has_any_tune(mods: list[Modification]) -> bool:
    """Check if the user picked a tune."""
    return current_tune(mods) != "No Tune"

assert_equal(has_any_tune(make_default_mods()), False)
assert_equal(has_any_tune(
    [Modification("Stage 2 Tune", 100, 0, True, "Tune", "")]), True)


def count_selected(mods: list[Modification]) -> int:
    """Count how many modifications the user has selected."""
    total = 0
    for mod in mods:
        if mod.selected:
            total = total + 1
    return total

assert_equal(count_selected(make_default_mods()), 0)
assert_equal(count_selected(
    [Modification("Exhaust", 15, -20, True, "Bolt-On", ""),
     Modification("Spark Plugs", 5, 0, False, "Bolt-On", "")]), 1)


def check_mod_choices(mods: list[Modification]) -> str:
    """
    Check the user's mods with the tuning rules. If something is wrong,
    return an error message that tells the user how to fix it. If everything
    is good, it returns an empty string.
    """
    if count_selected(mods) == 0:
        return ("Please choose a tune or tick at least one part before "
                "calculating.")
    if (is_mod_selected(mods, "Stage 2 Tune")
            and not is_mod_selected(mods, "Downpipe")):
        return ("A Stage 2 tune needs a downpipe. Tick Downpipe in Step B, "
                "or change the tune to Stage 1.")
    return ""

assert_equal(check_mod_choices(make_default_mods()),
             "Please choose a tune or tick at least one part before "
             "calculating.")
assert_equal(check_mod_choices(
    [Modification("Stage 2 Tune", 100, 0, True, "Tune", ""),
     Modification("Downpipe", 25, -10, False, "Bolt-On", "")]),
    "A Stage 2 tune needs a downpipe. Tick Downpipe in Step B, "
    "or change the tune to Stage 1.")
assert_equal(check_mod_choices(
    [Modification("Stage 2 Tune", 100, 0, True, "Tune", ""),
     Modification("Downpipe", 25, -10, True, "Bolt-On", "")]), "")


def total_hp_gain(mods: list[Modification]) -> int:
    """
    Add up the horsepower gain of every selected modification.
    A downpipe only gives half its gain without a tune.
    """
    tuned = has_any_tune(mods)
    total = 0
    for mod in mods:
        if mod.selected:
            if mod.name == "Downpipe" and not tuned:
                total = total + mod.hp_gain // 2
            else:
                total = total + mod.hp_gain
    return total

assert_equal(total_hp_gain(make_default_mods()), 0)
assert_equal(total_hp_gain(
    [Modification("Downpipe", 25, -10, True, "Bolt-On", "")]), 12)
assert_equal(total_hp_gain(
    [Modification("Downpipe", 25, -10, True, "Bolt-On", ""),
     Modification("Stage 1 Tune", 60, 0, True, "Tune", "")]), 85)
assert_equal(total_hp_gain(
    [Modification("Downpipe", 25, -10, True, "Bolt-On", ""),
     Modification("Stage 2 Tune", 100, 0, True, "Tune", "")]), 125)


def total_weight_change(mods: list[Modification]) -> int:
    """
    Add up the weight change of every selected modification.
    Weight is given in pounds.
    """
    total = 0
    for mod in mods:
        if mod.selected:
            total = total + mod.weight_change
    return total

assert_equal(total_weight_change(make_default_mods()), 0)
assert_equal(total_weight_change(
    [Modification("Exhaust", 15, -20, True, "Bolt-On", ""),
     Modification("Weight Reduction", 0, -100, True, "Weight", "")]), -120)


def power_to_weight(hp: int, weight: int) -> float:
    """
    Return horsepower per ton, rounded to one decimal place.
    A ton is 2,000 pounds.
    """
    if weight <= 0:
        return 0.0
    return round(hp / weight * 2000, 1)

assert_equal(power_to_weight(400, 4000), 200.0)
assert_equal(power_to_weight(510, 3965), 257.3)
assert_equal(power_to_weight(400, 0), 0.0)


def estimate_zero_to_sixty(old_time: float, old_hp: int, old_weight: int,
                           new_hp: int, new_weight: int) -> float:
    """
    Scale the stock 0-60 time by how much the pounds-per-horsepower
    ratio changed. Rounded to two decimal places.
    The engineering principle
    [ 1/2 * m * v² = P * t  ->  t = m * v² / (2P) ]
    is used to calculate the time.
    """
    old_ratio = old_weight / old_hp
    new_ratio = new_weight / new_hp
    return round(old_time * new_ratio / old_ratio, 2)

assert_equal(estimate_zero_to_sixty(4.0, 400, 4000, 400, 4000), 4.0)
assert_equal(estimate_zero_to_sixty(4.0, 400, 4000, 500, 4000), 3.2)
assert_equal(estimate_zero_to_sixty(4.0, 400, 4000, 510, 3965), 3.11)


def estimate_top_speed(old_top: int, old_hp: int, new_hp: int) -> int:
    """
    Estimate the new top speed. Drag power grows with speed cubed, so
    speed grows with the cube root of power: ** (1 / 3) is a cube root.
    """
    return round(old_top * (new_hp / old_hp) ** (1 / 3))

assert_equal(estimate_top_speed(155, 400, 400), 155)
assert_equal(estimate_top_speed(100, 100, 800), 200)
assert_equal(estimate_top_speed(155, 400, 510), 168)


def selected_mod_names(mods: list[Modification]) -> list[str]:
    """Return the names of the selected modifications."""
    names = []
    for mod in mods:
        if mod.selected:
            names.append(mod.name)
    return names

assert_equal(selected_mod_names(make_default_mods()), [])
assert_equal(selected_mod_names(
    [Modification("Exhaust", 15, -20, True, "Bolt-On", ""),
     Modification("Spark Plugs", 5, 0, False, "Bolt-On", "")]),
    ["Exhaust"])


def mod_label(mod: Modification) -> str:
    """
    Make a short label with the mod's name and how much hp and weight
    it adds or takes away (very short  decription).
    """
    return (mod.name + " (+" + str(mod.hp_gain) + " hp, "
            + str(mod.weight_change) + " lb)")

assert_equal(mod_label(Modification("Exhaust", 15, -20, False, "Exhaust",
                                    "")),
             "Exhaust (+15 hp, -20 lb)")


def describe_mod(mod: Modification) -> str:
    """
    Make a full label for a mod with its name, hp and weight change,
    and what the mod does (long description).
    """
    return mod_label(mod) + ": " + mod.description

assert_equal(describe_mod(Modification("Exhaust", 15, -20, False, "Bolt-On",
                                       "Lets gases out.")),
             "Exhaust (+15 hp, -20 lb): Lets gases out.")
assert_equal(describe_mod(Modification("Stage 2 Tune", 100, 0, False,
                                       "Tune", "Needs a downpipe.")),
             "Stage 2 Tune (+100 hp, 0 lb): Needs a downpipe.")


def describe_all(mods: list[Modification]) -> list[str]:
    """Make the full label for every mod in the list."""
    labels = []
    for mod in mods:
        labels.append(describe_mod(mod))
    return labels

assert_equal(describe_all([]), [])
assert_equal(describe_all([Modification("Exhaust", 15, -20, False,
                                        "Bolt-On", "Lets gases out.")]),
             ["Exhaust (+15 hp, -20 lb): Lets gases out."])


def checkbox_rows(mods: list[Modification]) -> list:
    """
    Make the checkbox rows for a group of mods. Each mod gets two lines containing
    the checkbox with its name and numbers, then what the mod does under it.
    A linebreak is used to space out the options so that they are not side by side.
    """
    rows = []
    for mod in mods:
        rows.append(CheckBox(make_field_name(mod.name), mod.selected))
        rows.append(mod_label(mod))
        rows.append(LineBreak())
        rows.append(mod.description)
        rows.append(LineBreak())
    return rows

assert_equal(checkbox_rows([]), [])
assert_equal(checkbox_rows([Modification("Exhaust", 15, -20, True,
                                         "Exhaust", "Lets gases out.")]),
             [CheckBox("exhaust", True), "Exhaust (+15 hp, -20 lb)",
              LineBreak(), "Lets gases out.", LineBreak()])


def part_group(mods: list[Modification], title: str,
               category: str) -> list:
    """
    Make a small heading for a group of parts and put
    the checkboxes for those parts under it.
    """
    return [Header(title, 4)] + checkbox_rows(mods_in_category(mods,
                                                                category))

assert_equal(part_group(make_default_mods(), "Paint", "Paint"),
             [Header("Paint", 4)])
assert_equal(len(part_group(make_default_mods(), "Ignition", "Ignition")),
             6)


def performance_verdict(state: State) -> str:
    """Compare stock and modified 0-60 times and describe the result."""
    if state.mod_accel < state.car_accel:
        saved = round(state.car_accel - state.mod_accel, 2)
        return ("Your build is quicker! It should hit 60 MPH about "
                + str(saved) + " seconds sooner.")
    return "These mods are not expected to make your car any quicker."

# Tests for performance_verdict are below, after the test states are made.


def site_description() -> str:
    """Return the one-sentence description of the website."""
    return ("ModMyRide estimates how modifications change a BMW's "
            "horsepower, power-to-weight ratio, 0-60 time, and top speed.")

assert_equal(site_description()[:9], "ModMyRide")


def site_sources() -> list[str]:
    """Return the list of sources used to build the website."""
    return ["Drafter documentation", "Bakery textbook", "Claude LLM"]

assert_equal(len(site_sources()), 3)


def site_planning() -> list[str]:
    """Return the names of the project's planning documents."""
    return ["Ripanti CS1 Final Project 0: Pick a Problem",
            "Ripanti CS1 Final Project 1: Design"]

assert_equal(len(site_planning()), 2)


def site_links() -> list[str]:
    """Return the list of links related to the project."""
    return ["https://github.com/gripanti/Car-Modification-App/"]

assert_equal(site_links(),
             ["https://github.com/gripanti/Car-Modification-App/"])


def about_section() -> list:
    """
    Make the "About This Site" section for the home page.
    It uses the same helper functions as set_site_information so the
    information always matches.
    """
    return [
        Header("About This Site", 3),
        Header("Author", 4),
        "Grayden Ripanti",
        Header("Description", 4),
        site_description(),
        Header("Sources", 4),
        BulletedList(site_sources()),
        Header("Planning", 4),
        BulletedList(site_planning()),
        Header("Links", 4),
        BulletedList(site_links()),
    ]

assert_equal(len(about_section()), 11)
assert_equal(about_section()[1], Header("Author", 4))
assert_equal(about_section()[2], "Grayden Ripanti")


def how_it_works() -> list[str]:
    """The three steps on the home page that explain how to use the site."""
    return ["Enter your BMW's stock horsepower, weight, 0-60 time, "
            "and top speed.",
            "Pick a tune and any parts you are thinking about adding.",
            "See your estimated new numbers next to your stock numbers."]

assert_equal(len(how_it_works()), 3)


def style_website() -> None:
    """
    Adds colors and fonts to the website.
    I used an advanced technique here. add_website_css is a drafter function
    that adds colors, fonts, and spacing. The first part
    picks what gets styled (ex. "button" or "h1")
    and the second part is the styles that get applied.
    This function does not get unit tested because
    it only changes how the site looks and has no other function.
    """
    add_website_css("body", "font-family: Arial, Helvetica, sans-serif; "
                    "background-color: #f4f6f9; color: #1a1a1a;")
    add_website_css("h1, h2, h3", "color: #1c69d4;")
    add_website_css("button", "background-color: #1c69d4; color: white; "
                    "border: none; border-radius: 6px; "
                    "padding: 8px 16px; margin: 4px;")
    add_website_css("table", "border-collapse: collapse; "
                    "background-color: white;")
    add_website_css("th, td", "border: 1px solid #c8d1dc; "
                    "padding: 6px 12px;")


# Routes

@route
def index(state: State) -> Page:
    """
    Home page: introduces my app and shows the steps for how to use it.
    The site information is at the bottom of this page.
    """
    content = [
        Header("ModMyRide"),
        "The BMW Performance Calculator",
        Header("How It Works", 3),
        NumberedList(how_it_works()),
        Button("Get Started", car_input_page),
    ]
    content.extend(about_section())
    return Page(state, content)


@route
def car_input_page(state: State) -> Page:
    """
    On the input page, the user types in the car's stock performance numbers.
    The user is also given the option to move to the next page
    or go back home.
    """
    content = [Header("Step 1 of 2: Enter Your Car's Stock Stats", 2)]
    if state.error_message != "":
        content.append("Error: " + state.error_message)
    content.extend([
        "Tip: you can find these numbers in your owner's manual or on "
        "BMW's website. Whole numbers and decimals (like 4.4 or 155.0) "
        "both work.",
        "Horsepower:", TextBox("horsepower", str(state.car_hp)),
        "Weight (lb):", TextBox("weight", str(state.car_weight)),
        "0-60 MPH time (seconds):",
        TextBox("zero_to_sixty", str(state.car_accel)),
        "Top speed (MPH):", TextBox("top_speed", str(state.car_top)),
        Button("Next: Choose Mods", save_car_stats),
        Button("Back to Home", index),
    ])
    return Page(state, content)


@route
def save_car_stats(state: State, horsepower: str, weight: str,
                   zero_to_sixty: str, top_speed: str) -> Page:
    """
    Check the four stock values. If any is not a positive number, show the
    input page again with an error. If everything checks out, save them
    and move on.
    """
    if not (is_positive_number(horsepower) and is_positive_number(weight)
            and is_positive_number(zero_to_sixty)
            and is_positive_number(top_speed)):
        state.error_message = ("All four values must be positive numbers. "
                               "Please try again.")
        return car_input_page(state)
    state.car_hp = round(float(horsepower))
    state.car_weight = round(float(weight))
    state.car_accel = float(zero_to_sixty)
    state.car_top = round(float(top_speed))
    state.error_message = ""
    return modification_page(state)


@route
def modification_page(state: State) -> Page:
    """
    On the mod page, the user picks a tune from the drop-down and checks
    off any parts they want. The parts are split into small groups so the
    page isn't cluttered, and each one says what it does.
    The user will have the option to calculate the performance results
    or go back to car stats.
    """
    mods = state.selected_mods
    content = [Header("Step 2 of 2: Choose Your Modifications", 2)]
    if state.error_message != "":
        content.append("Error: " + state.error_message)
        content.append(LineBreak())
    content.extend([
        "Work through the three steps below, then click Calculate Results. "
        "Every step is optional, but you need to pick at least one mod.",
        Header("Step A: Pick a Tune (optional)", 3),
        "A tune reprograms the car's computer. You can only install one. "
        "Not sure? Stage 1 is the safe choice for a car with no other "
        "mods.",
        SelectBox("tune", tune_options(mods), current_tune(mods)),
        BulletedList(describe_all(mods_in_category(mods, "Tune"))),
        Header("Step B: Add Bolt-On Parts (optional)", 3),
        "Tick every part you want to add.",
    ])
    content.extend(part_group(mods, "Air Going In", "Intake"))
    content.extend(part_group(mods, "Air Going Out", "Exhaust"))
    content.extend(part_group(mods, "Ignition", "Ignition"))
    content.append(Header("Step C: Reduce Weight (optional)", 3))
    content.extend(checkbox_rows(mods_in_category(mods, "Weight")))
    content.append(Button("Calculate Results", select_modification))
    content.append(Button("Back to Car Stats", car_input_page))
    return Page(state, content)


@route
def select_modification(state: State, tune: str, cold_air_intake: bool,
                        charge_pipe: bool, upgraded_intercooler: bool,
                        downpipe: bool, exhaust: bool, spark_plugs: bool,
                        lightweight_wheels: bool,
                        weight_reduction: bool) -> Page:
    """
    Save the tune the user picked and which checkboxes were ticked. If the
    choices break a tuning rule, send the user back to the modification page
    with an error. If not, calculate the results.
    """
    """
    A dictionary is used here which is an advanced technique. Drafter passes each
    checkbox in as its own true or false parameter.
    To copy those values onto the matching Modification objects, this
    dictionary pairs each checkbox's name with whether it was ticked.
    For example, choices["exhaust"] gives back the value of the
    exhaust parameter. The loop below turns each mod's name into its
    checkbox name with make_field_name
    (ex. "Cold Air Intake" -> "cold_air_intake"), looks that name up in
    the dictionary, and saves the True/False result in mod.selected.
    The tunes come from the drop-down instead, so a tune is only
    selected if its name matches what the user picked.
    """
    choices = {"cold_air_intake": cold_air_intake,
               "charge_pipe": charge_pipe,
               "upgraded_intercooler": upgraded_intercooler,
               "downpipe": downpipe, "exhaust": exhaust,
               "spark_plugs": spark_plugs,
               "lightweight_wheels": lightweight_wheels,
               "weight_reduction": weight_reduction}
    for mod in state.selected_mods:
        if mod.category == "Tune":
            mod.selected = mod.name == tune
        else:
            mod.selected = choices[make_field_name(mod.name)]
    problem = check_mod_choices(state.selected_mods)
    if problem != "":
        state.error_message = problem
        return modification_page(state)
    state.error_message = ""
    return calculate_performance(state)


@route
def calculate_performance(state: State) -> Page:
    """Calculate every modified value from the stock values and the mods."""
    state.mod_hp_gain = total_hp_gain(state.selected_mods)
    state.mod_hp = state.car_hp + state.mod_hp_gain
    state.mod_weight = (state.car_weight
                        + total_weight_change(state.selected_mods))
    state.mod_accel = estimate_zero_to_sixty(state.car_accel, state.car_hp,
                                             state.car_weight, state.mod_hp,
                                             state.mod_weight)
    state.mod_top = estimate_top_speed(state.car_top, state.car_hp,
                                       state.mod_hp)
    return results_page(state)


@route
def results_page(state: State) -> Page:
    """Results page: a stock vs. modified comparison table."""
    return Page(state, [
        Header("Your Estimated Results", 2),
        Table([
            ["Stat", "Stock", "Modified"],
            ["Horsepower", str(state.car_hp), str(state.mod_hp)],
            ["Weight (lb)", str(state.car_weight), str(state.mod_weight)],
            ["Power-to-weight (hp per ton)",
             str(power_to_weight(state.car_hp, state.car_weight)),
             str(power_to_weight(state.mod_hp, state.mod_weight))],
            ["0-60 MPH (s)", str(state.car_accel), str(state.mod_accel)],
            ["Top speed (MPH)", str(state.car_top), str(state.mod_top)],
        ]),
        "Horsepower gained: +" + str(state.mod_hp_gain) + " hp",
        performance_verdict(state),
        "Selected mods:",
        BulletedList(selected_mod_names(state.selected_mods)),
        Button("Change Mods", modification_page),
        Button("Start Over", reset_page),
    ])


@route
def reset_page(state: State) -> Page:
    """
    Start-over page: asks the user to confirm if they want to clear
    everything and return to the home page.
    """
    return Page(state, [
        Header("Start Over?", 2),
        "This clears your car's stats and every selected modification.",
        Button("Yes, Start a New Build", start_over),
        Button("No, Back to Results", results_page),
    ])


@route
def start_over(state: State) -> Page:
    """Reset the State to a blank build and go back to the home page."""
    return index(make_starting_state())

# Route tests

def make_test_state() -> State:
    """Return a State with a 400 hp, 4,000 lb car entered and no mods."""
    return State(400, 4000, 4.0, 155, make_default_mods(), 0, 0, 0, 0.0, 0,
                 "")


def make_stage_1_state() -> State:
    """Return the test car with Stage 1, intake, downpipe and exhaust."""
    mods = make_default_mods()
    mods[0].selected = True
    mods[2].selected = True
    mods[5].selected = True
    mods[6].selected = True
    return State(400, 4000, 4.0, 155, mods, 510, 110, 3965, 3.11, 168, "")


def make_stage_2_state() -> State:
    """Return the test car with Stage 2, intake, downpipe and exhaust."""
    mods = make_default_mods()
    mods[1].selected = True
    mods[2].selected = True
    mods[5].selected = True
    mods[6].selected = True
    return State(400, 4000, 4.0, 155, mods, 550, 150, 3965, 2.88, 172, "")


# performance_verdict test
assert_equal(performance_verdict(make_stage_1_state()),
             "Your build is quicker! It should hit 60 MPH about "
             "0.89 seconds sooner.")
no_gain_state = make_test_state()
no_gain_state.mod_accel = 4.0
assert_equal(performance_verdict(no_gain_state),
             "These mods are not expected to make your car any quicker.")

# index
assert_equal(index(make_starting_state()), Page(make_starting_state(), [
    Header("ModMyRide"),
    "The BMW Performance Calculator",
    Header("How It Works", 3),
    NumberedList(how_it_works()),
    Button("Get Started", car_input_page),
] + about_section()))

# car_input_page: header, tip, 4 labels, 4 text boxes, 2 buttons
assert_equal(car_input_page(make_test_state()).state, make_test_state())
assert_equal(len(car_input_page(make_test_state()).content), 12)

# save_car_stats: good input moves on and stores the numbers
assert_equal(save_car_stats(make_starting_state(), "400", "4000", "4.0",
                            "155").state, make_test_state())
# save_car_stats: decimals work too (my tester typed 100.0)
assert_equal(save_car_stats(make_starting_state(), "400", "4000", "4.0",
                            "155.0").state, make_test_state())
# save_car_stats: bad input stays put and sets an error
bad_input_state = make_starting_state()
bad_input_state.error_message = ("All four values must be positive "
                                 "numbers. Please try again.")
assert_equal(save_car_stats(make_starting_state(), "abc", "4000", "4.0",
                            "155").state, bad_input_state)

# modification_page: counts everything on the page (headers, text, the
# drop-down, 5 items for each of the 8 checkbox mods, and 2 buttons)
assert_equal(len(modification_page(make_test_state()).content), 54)
assert_equal(modification_page(make_test_state()).state, make_test_state())
# modification_page: the drop-down starts on the tune the user already
# picked
assert_equal(SelectBox("tune", ["No Tune", "Stage 1 Tune", "Stage 2 Tune"],
                       "Stage 1 Tune")
             in modification_page(make_stage_1_state()).content, True)

# select_modification: Stage 1 build
assert_equal(select_modification(make_test_state(), "Stage 1 Tune", True,
                                 False, False, True, True, False, False,
                                 False).state,
             make_stage_1_state())
# select_modification: Stage 2 build
assert_equal(select_modification(make_test_state(), "Stage 2 Tune", True,
                                 False, False, True, True, False, False,
                                 False).state,
             make_stage_2_state())
# select_modification: nothing chosen gives an error
no_mods_state = make_test_state()
no_mods_state.error_message = ("Please choose a tune or tick at least one "
                               "part before calculating.")
assert_equal(select_modification(make_test_state(), "No Tune", False, False,
                                 False, False, False, False, False,
                                 False).state,
             no_mods_state)
# select_modification: Stage 2 without a downpipe gives an error
no_downpipe_state = make_test_state()
no_downpipe_state.selected_mods[1].selected = True
no_downpipe_state.error_message = ("A Stage 2 tune needs a downpipe. Tick "
                                   "Downpipe in Step B, or change the tune "
                                   "to Stage 1.")
assert_equal(select_modification(make_test_state(), "Stage 2 Tune", False,
                                 False, False, False, False, False, False,
                                 False).state,
             no_downpipe_state)

# calculate_performance
stage_2_choices_only = make_stage_2_state()
stage_2_choices_only.mod_hp = 0
stage_2_choices_only.mod_hp_gain = 0
stage_2_choices_only.mod_weight = 0
stage_2_choices_only.mod_accel = 0.0
stage_2_choices_only.mod_top = 0
assert_equal(calculate_performance(stage_2_choices_only).state,
             make_stage_2_state())

# results_page
assert_equal(results_page(make_stage_1_state()).state, make_stage_1_state())
assert_equal(len(results_page(make_stage_1_state()).content), 8)

# reset_page
assert_equal(reset_page(make_stage_1_state()), Page(make_stage_1_state(), [
    Header("Start Over?", 2),
    "This clears your car's stats and every selected modification.",
    Button("Yes, Start a New Build", start_over),
    Button("No, Back to Results", results_page),
]))

# start_over
assert_equal(start_over(make_stage_2_state()).state, make_starting_state())


set_site_information(
    author = "Grayden Ripanti",
    description = site_description(),
    sources = site_sources(),
    planning = site_planning(),
    links = site_links()
)
style_website()
start_server(make_starting_state())
