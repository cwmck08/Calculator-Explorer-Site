from drafter import *
from dataclasses import dataclass
import math
import matplotlib.pyplot as plt


set_website_title("Concentration Explorer")
set_site_information(
    author="Carter McKissick",
    description="Calculate concentration and average reaction rate easily using this simple website.",
    sources="",
    planning=[],
    links=[]
)
hide_debug_information()

@dataclass
class Calculation:
    calculation_type: str
    initial_concentration: float
    final_concentration: float
    time: float
    result: float
    units: str


@dataclass
class State:
    initial_concentration: float
    rate_constant: float
    elapsed_time: float
    final_concentration: float
    average_reaction_rate: float
    calculations: list[Calculation]

def concentration_formula(initial: float, rate: float, time: float) -> float:
    '''
    Calculates the final concentration of a reactant for a first-order reaction
    
    parameters:
        initial (float): The initial concentration in mol/L
        rate (float): The rate constant for the reaction
        time (float): The total time for the reaction in seconds
    
    returns:
        float: The final concentration in mol/L
    
    '''
    return initial * math.exp(-rate * time)

assert_equal(concentration_formula(1.0, 0.2, 5.0), 0.3679)
assert_equal(concentration_formula(0.0, 0.2, 5.0), 0.0)
assert_equal(concentration_formula(1.0, 1.0, 5.0), 0.0067)
assert_equal(concentration_formula(1.0, 0.2, 0.0), 1.0)

def reaction_rate_formula(initial: float, final: float, time: float) -> float:
    '''
    Calculates average reaction rate
    
    parameters:
        initial (float): The initial concentration in mol/L
        final (float): The final concentration in mol/L
        time (float): The total time for the reaction in seconds
    
    returns:
        float: The average reaction rate in mol/L ⋅ sec
    '''
    if final > initial:
        return 0.0
    return (initial - final) / time

assert_equal(reaction_rate_formula(0.8, 0.3, 10.0), 0.05)
assert_equal(reaction_rate_formula(0.0, 0.3, 10.0), 0.0)
assert_equal(reaction_rate_formula(2.5, 0.3, 4.0), 0.55)

def valid_reaction_rate(initial: float, final: float, time: float) -> bool:
    '''
    Checks whether the provided values will produce a valid reaction rate
    
    parameters:
        initial (float): The initial concentration in mol/L
        rate (float): The final concentration in mol/L
        time (float): The total time for the reaction in seconds
    
    returns:
        bool: True if the values are valid, False otherwise
    '''

    if initial <= 0:
        return False
    elif final < 0:
        return False
    elif final > initial:
        return False
    elif time <= 0:
        return False
    else:
        return True
    
assert_equal(valid_reaction_rate(0.8, 0.3, 10.0), True)
assert_equal(valid_reaction_rate(-1.0, 0.3, 10.0), False)
assert_equal(valid_reaction_rate(0.8, -0.1, 10.0), False)
assert_equal(valid_reaction_rate(0.2, 0.3, 10.0), False)
assert_equal(valid_reaction_rate(0.8, 0.3, -2.0), False)

def describe_calculation(calculation: Calculation) -> str:
    '''
    Creates a readable description of a saved calculation for the history page.

    parameters:
        calculation (Calculation): A previously completed calculation

    returns:
        str: A detailed string containing the calculation type, inputs, result, and units
    '''
    if calculation.calculation_type == "Concentration":
        return (
            f"Concentration: "
            f"Initial = {calculation.initial_concentration} mol/L, "
            f"Time = {calculation.time} s → "
            f"Final = {round(calculation.result, 4)} mol/L"
        )
    else:  # Reaction Rate
        return (
            f"Reaction Rate: "
            f"{calculation.initial_concentration} → {calculation.final_concentration} mol/L "
            f"in {calculation.time} s → "
            f"{round(calculation.result, 4)} mol/L/s"
        )

@route
def index(state: State) -> Page:
    '''
    Displays the home page of the website
    
    Provides a brief introduction and navigation buttons to the other pages.

    parameters:
        state (State): stores website information

    returns:
        The homepage as a Page
    '''
    
    return Page(state, [
        Header("Concentration Explorer"),

        "Welcome to Concentration Explorer!",

        "A website designed to help students "
        "understand chemical reactions and concentration.",

        Header("Explore the Website", 2),

        Button("Concentration Calculator",
               "concentration_calculator"),

        Button("Reaction Rate Calculator",
               "reaction_rate_calculator"),

        Button("Concentration Graph",
               "concentration_graph"),

        Button("Learning Center",
               "learning_center"),

        Button("Calculation History",
               "calculation_history"),

        Button("Reaction Rate Examples",
               "reaction_rate_examples")
    ])

@route
def concentration_calculator(state: State) -> Page:
    '''
    Displays the concentration calculator page.

    Allows the user to enter initial concentration, rate constant, and elapsed time.

    parameters:
        state (State): stores current calculator information

    returns:
        A page containing the concentration calculator inputs
    '''
    
    return Page(state, [
        Header("Concentration Calculator"),

        "Calculate how much of a reactant remains "
        "after a certain amount of time.",

        "\n Initial Concentration (mol/L):",

        TextBox("initial", state.initial_concentration, "number"),

        "\n Reaction Rate Constant:",

        TextBox("rate", state.rate_constant, "number"),

        "\n Elapsed Time (seconds):",

        TextBox("time_value", state.elapsed_time, "number"),

        Button("Calculate", "calculate_concentration"),

        Button("Home", "index")
    ])

@route
def calculate_concentration(state: State, initial: float, rate: float, time_value: float) -> Page:
    '''
    Calculates the final concentration of a reactant.

    Uses the initial concentration, rate constant, and elapsed time. 
    Saves the calculation in the history.

    parameters:
        state (State): stores website information
        initial (float): The initial concentration in mol/L
        rate (float): The rate constant for the reaction
        time_value (float): The total time for the reaction in seconds

    returns:
        A page displaying the calculation results
    '''
    
    if initial <= 0:
        return Page(state, [
            "Initial concentration must be greater than zero.",
            Button("Try Again", "concentration_calculator")
        ])

    elif rate < 0:
        return Page(state, [
            "Reaction rate constant cannot be negative.",
            Button("Try Again", "concentration_calculator")
        ])

    elif time_value < 0:
        return Page(state, [
            "Time cannot be negative.",
            Button("Try Again", "concentration_calculator")
        ])

    state.initial_concentration = initial
    state.rate_constant = rate
    state.elapsed_time = time_value

    state.final_concentration = concentration_formula(
        initial, rate, time_value
    )


    state.calculations.append(
        Calculation(
            "Concentration",
            initial,
            state.final_concentration,
            time_value,
            state.final_concentration,
            "mol/L"
        )
    )

    return Page(state, [
        Header("Concentration Results"),

        "\n Initial Concentration: "
        + str(initial) + " mol/L",

        "\n Final Concentration: "
        + str(round(state.final_concentration, 4))
        + " mol/L",

        "\n Elapsed Time: "
        + str(time_value) + " seconds",

        Button("View Graph", "concentration_graph"),

        Button("View History", "calculation_history"),

        Button("Calculate Again", "concentration_calculator"),

        Button("Home", "index")
    ])


@route
def reaction_rate_calculator(state: State) -> Page:
    '''
    Displays the reaction rate calculator page.

    Allows the user to enter starting concentration, ending concentration, and reaction time.

    parameters:
        state (State): stores website information

    returns:
        A page containing the reaction rate calculator inputs
    '''
    
    return Page(state, [
        Header("Reaction Rate Calculator"),

        "Calculate the average reaction rate of a reactant.",

        "\n Starting Concentration (mol/L):",
        TextBox("starting_concentration", state.initial_concentration, "number"),

        "\n Ending Concentration (mol/L):",
        TextBox("ending_concentration", state.final_concentration, "number"),

        "\n Reaction Time (seconds):",
        TextBox("reaction_time", state.elapsed_time, "number"),

        Button("Calculate Reaction Rate", "calculate_reaction_rate"),

        Button("Home", "index")
    ])

@route
def calculate_reaction_rate(state: State, starting_concentration: float, ending_concentration: float, reaction_time: float) -> Page:
    '''
    Calculates the average reaction rate of a reactant.

    Validates the input values, performs the calculation, and saves it to the history.

    parameters:
        state (State): stores website information
        starting_concentration (float): The starting concentration in mol/L
        ending_concentration (float): The ending concentration in mol/L
        reaction_time (float): The time it takes for the reaction to occur in seconds

    returns:
        A page displaying the reaction rate result or an error message
    '''

    if not valid_reaction_rate(
        starting_concentration, ending_concentration, reaction_time
    ):
        return Page(state, [
            "Please enter valid reaction rate values.",

            Button("Try Again", "reaction_rate_calculator")
        ])


    state.average_reaction_rate = reaction_rate_formula(
        starting_concentration, ending_concentration, reaction_time
    )


    state.calculations.append(
        Calculation(
            "Reaction Rate",
            starting_concentration,
            ending_concentration,
            reaction_time,
            state.average_reaction_rate,
            "mol/L/s"
        )
    )

    return Page(state, [
        Header("Reaction Rate Results"),

        "Starting Concentration: "
        + str(starting_concentration) + " mol/L",

        "\n Ending Concentration: "
        + str(ending_concentration) + " mol/L",

        "\n Time Elapsed: "
        + str(reaction_time) + " seconds",

        "\n Average Reaction Rate: "
        + str(round(state.average_reaction_rate, 4))
        + " mol/L/s",

        Button("Calculate Again", "reaction_rate_calculator"),

        Button("View History", "calculation_history"),

        Button("Home", "index")
    ])

@route
def concentration_graph(state: State) -> Page:
    '''
    Creates a graph showing how concentration changes over time.

    Uses the current initial concentration, rate constant, and elapsed time 
    stored in the state to generate the data points. Falls back to sensible 
    default values if the user has not yet performed a calculation.

    parameters:
        state (State): stores calculator information

    returns:
        A page displaying the concentration graph
    '''
    # Use better defaults if the user hasn't calculated anything yet
    initial = state.initial_concentration if state.initial_concentration > 0 else 1.0
    rate = state.rate_constant if state.rate_constant >= 0 else 0.2
    total_time = state.elapsed_time if state.elapsed_time > 0 else 10.0

    times = []
    concentrations = []

    # Generate more points for a smoother curve
    steps = 21
    for step in range(steps):
        point_time = total_time * step / (steps - 1)
        point_concentration = concentration_formula(initial, rate, point_time)
        times.append(point_time)
        concentrations.append(point_concentration)

    plt.figure(figsize=(8, 5))
    plt.plot(times, concentrations, marker="o", markersize=4, linewidth=2, color="#1f77b4")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Concentration (mol/L)")
    plt.title(f"Concentration Over Time\n[A]₀ = {initial} mol/L,  k = {rate},  t = {total_time} s")
    plt.grid(True, linestyle="--", alpha=0.7)
    plt.tight_layout()

    # Helpful message depending on whether real data was used
    if state.elapsed_time <= 0 or state.initial_concentration <= 0:
        info_message = ("Showing default example values. "
                        "Go to the Concentration Calculator to graph your own data.")
    else:
        info_message = (f"Graphing: Initial = {initial} mol/L, "
                        f"Rate Constant = {rate}, Time = {total_time} s")

    return Page(state, [
        Header("Concentration Graph"),

        info_message,

        MatPlotLibPlot(),

        "This graph shows the exponential decay of concentration "
        "for a first-order reaction: [A]ₜ = [A]₀ · e^(-kt)",

        Button("Calculate New Values", "concentration_calculator"),
        Button("Home", "index")
    ])

@route
def learning_center(state: State) -> Page:
    '''
    Displays educational information about concentration and reaction rates.

    parameters:
        state (State): stores the website information

    returns:
        A page containing chemistry explanations and formulas
    '''
    
    return Page(state, [
        Header("Learning Center"),

        Header("What is Concentration?", 2),

        "Concentration measures how much of a substance "
        "is present in a given volume.",

        Header("What is Reaction Rate?", 2),

        "Reaction rate measures how quickly reactants "
        "are consumed or products are formed.",

        Header("What is a Rate Constant?", 2),

        "The rate constant describes the speed of a reaction "
        "under specified conditions.",

        Header("First-Order Reaction Equation", 2),

        "[A]t = [A]0 * e^(-kt)",

        "This equation calculates concentration over time "
        "for a first-order reaction.",

        Header("Average Reaction Rate Equation", 2),

        "Rate = (Initial Concentration - Final Concentration) "
        "/ Time Elapsed",

        Button("Concentration Calculator",
               "concentration_calculator"),

        Button("Reaction Rate Calculator",
               "reaction_rate_calculator"),

        Button("Home", "index")
    ])

@route
def clear_history(state: State) -> Page:
    '''
    Clears all previously saved calculations from the history.

    parameters:
        state (State): stores website information and calculation history

    returns:
        The calculation history page (now empty)
    '''
    state.calculations = []
    return calculation_history(state)
    
@route
def calculation_history(state: State) -> Page:
    '''
    Displays previously completed calculations.

    parameters:
        state (State): stores website information and calculation history

    returns:
        A page showing the list of previous calculations
    '''
    history_items = []

    for calculation in state.calculations:
        history_items.append(
            describe_calculation(calculation)
        )

    if len(state.calculations) == 0:
        return Page(state, [
            Header("Calculation History"),
            "You have not completed any calculations yet.",
            Button("Concentration Calculator", "concentration_calculator"),
            Button("Reaction Rate Calculator", "reaction_rate_calculator"),
            Button("Home", "index")
        ])

    return Page(state, [
        Header("Calculation History"),
        "Here are your previous calculations:",
        BulletedList(history_items),

        Button("Clear History", "clear_history"),          # ← new button

        Button("Concentration Calculator", "concentration_calculator"),
        Button("Reaction Rate Calculator", "reaction_rate_calculator"),
        Button("Home", "index")
    ])

@route
def reaction_rate_examples(state: State) -> Page:
    '''
    Displays example problems for calculating average reaction rate.

    parameters:
        state (State): stores the website information

    returns:
        A page containing worked reaction rate examples
    '''
    return Page(state, [
        Header("Reaction Rate Examples"),

        "Learn how to calculate average reaction rate with these step-by-step examples.",

        Header("Formula", 2),
        "Rate = (Initial Concentration − Final Concentration) / Time Elapsed\nUnits: mol/L/s",

        Header("Example 1", 2),
        "Initial Concentration: 0.80 mol/L\nFinal Concentration: 0.30 mol/L\nTime Elapsed: 10 seconds\n\nCalculation: (0.80 − 0.30) / 10\nAnswer: 0.05 mol/L/s",

        Header("Example 2", 2),
        "Initial Concentration: 1.20 mol/L\nFinal Concentration: 0.60 mol/L\nTime Elapsed: 5 seconds\n\nCalculation: (1.20 − 0.60) / 5\nAnswer: 0.12 mol/L/s",

        Header("Example 3", 2),
        "Initial Concentration: 2.00 mol/L\nFinal Concentration: 1.50 mol/L\nTime Elapsed: 5 seconds\n\nCalculation: (2.00 − 1.50) / 5\nAnswer: 0.10 mol/L/s",

        Header("Try It Yourself", 2),
        "Ready to calculate your own reaction rate?",

        Button("Go to Reaction Rate Calculator", "reaction_rate_calculator"),
        Button("Home", "index")
    ])

#assert_equal tests for routes

# ---------- index ----------
s = State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, [])
assert_has(index(s), "Concentration Explorer")
assert_has(index(s), Button("Reaction Rate Calculator", "reaction_rate_calculator"))
assert_has(index(s), Button("Concentration Calculator", "concentration_calculator"))

# ---------- concentration_calculator ----------
s = State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, [])
assert_has(concentration_calculator(s), "Concentration Calculator")
assert_has(concentration_calculator(s), Button("Calculate", "calculate_concentration"))

# ---------- calculate_concentration ----------
s = State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, [])
result = calculate_concentration(s, 1.0, 0.2, 5.0)
assert_equal(round(s.final_concentration, 4), 0.3679)
assert_equal(len(s.calculations), 1)
assert_equal(s.calculations[0].calculation_type, "Concentration")
assert_has(result, "Concentration Results")

# invalid inputs
s = State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, [])
assert_has(calculate_concentration(s, 0.0, 0.2, 5.0), "Initial concentration must be greater than zero.")
assert_has(calculate_concentration(s, 1.0, -0.2, 5.0), "Reaction rate constant cannot be negative.")
assert_has(calculate_concentration(s, 1.0, 0.2, -5.0), "Time cannot be negative.")

# ---------- reaction_rate_calculator ----------
s = State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, [])
assert_has(reaction_rate_calculator(s), "Reaction Rate Calculator")
assert_has(reaction_rate_calculator(s), Button("Calculate Reaction Rate", "calculate_reaction_rate"))

# ---------- calculate_reaction_rate ----------
s = State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, [])
result = calculate_reaction_rate(s, 0.8, 0.3, 10.0)
assert_equal(round(s.average_reaction_rate, 4), 0.05)
assert_equal(len(s.calculations), 1)
assert_equal(s.calculations[0].calculation_type, "Reaction Rate")
assert_has(result, "Reaction Rate Results")

# invalid inputs
s = State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, [])
assert_has(calculate_reaction_rate(s, -1.0, 0.3, 10.0), "Please enter valid reaction rate values.")
assert_has(calculate_reaction_rate(s, 0.2, 0.3, 10.0), "Please enter valid reaction rate values.")
assert_has(calculate_reaction_rate(s, 0.8, 0.3, -2.0), "Please enter valid reaction rate values.")

# ---------- concentration_graph ----------
s = State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, [])
assert_has(concentration_graph(s), "Concentration Graph")

# default-fallback path (empty state)
s = State(0.0, 0.0, 0.0, 0.0, 0.0, [])
assert_has(concentration_graph(s), "Showing default example values.")

# ---------- learning_center ----------
s = State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, [])
assert_has(learning_center(s), "Learning Center")
assert_has(learning_center(s), "[A]t = [A]0 * e^(-kt)")

# ---------- reaction_rate_examples ----------
s = State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, [])
assert_has(reaction_rate_examples(s), "Reaction Rate Examples")
assert_has(reaction_rate_examples(s), "Example 1")

# ---------- calculation_history: empty ----------
s = State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, [])
assert_has(calculation_history(s), "You have not completed any calculations yet.")

# ---------- calculation_history: non-empty ----------
s = State(1.0, 0.2, 5.0, 0.3679, 0.0, [
    Calculation("Concentration", 1.0, 0.3679, 5.0, 0.3679, "mol/L"),
    Calculation("Reaction Rate", 0.8, 0.3, 10.0, 0.05, "mol/L/s"),
])
assert_has(calculation_history(s), "Here are your previous calculations:")
assert_has(calculation_history(s), "Concentration: Initial = 1.0 mol/L")
assert_has(calculation_history(s), "Reaction Rate: 0.8 → 0.3 mol/L")

# ---------- clear_history ----------
s = State(1.0, 0.2, 5.0, 0.3679, 0.0, [
    Calculation("Concentration", 1.0, 0.3679, 5.0, 0.3679, "mol/L"),
])
result = clear_history(s)
assert_equal(len(s.calculations), 0)
assert_has(result, "You have not completed any calculations yet.")

start_server(State(1.0, 0.2, 5.0, 0.36787944117144233, 0.0, []))
