from dataclasses import dataclass, field
from math import sin, cos, radians, sqrt
from drafter import *
import matplotlib.pyplot as plt

set_site_information(
    "Sydney Whittaker",
    "An educational rocket trajectory calculator.",
    ["OpenStax College Physics 2e: Projectile Motion"],
    ["Rocket Trajectory Estimator: Enter velocity, starting "
     "height, and launch angle to calculate projectile motion."],
    []
)
#hide_debug_information()
set_website_framed(False)

# Gravity constant (meters per second squared)
GRAVITY = 9.81


@dataclass
class Trajectory:
    """Stores the results of one rocket calculation."""
    velocity: float
    starting_height: float
    launch_angle: float
    maximum_height: float
    flight_time: float
    horizontal_distance: float


@dataclass
class State:
    """Stores user inputs and previous rocket calculations."""
    velocity: str = ""
    starting_height: str = ""
    launch_angle: str = ""
    saved_trajectories: list[Trajectory] = field(default_factory=list)
    message: str = ""

def format_sig_figs(number: float) -> str:
    """Formats a number to three significant figures."""
    return format(number, ".3g")

def calculate_values(
    velocity: float,
    starting_height: float,
    launch_angle: float
) -> Trajectory:
    """Calculates the rocket's height, flight time, and distance."""

    angle = radians(launch_angle)

    vertical_velocity = velocity * sin(angle)
    horizontal_velocity = velocity * cos(angle)

    # Calculate the time until the rocket reaches the ground.
    flight_time = (
        vertical_velocity
        + sqrt(vertical_velocity ** 2
               + 2 * GRAVITY * starting_height)
    ) / GRAVITY

    # Calculate maximum height.
    maximum_height = (
        starting_height
        + vertical_velocity ** 2 / (2 * GRAVITY)
    )

    # Calculate horizontal distance.
    horizontal_distance = horizontal_velocity * flight_time

    return Trajectory(
        velocity,
        starting_height,
        launch_angle,
        maximum_height,
        flight_time,
        horizontal_distance
    )

# This function is difficult to unit test because it creates
# and displays a visual graph instead of returning a value.
# The graph can be checked visually by running the website
# and testing different rocket trajectories.
def draw_graph(trajectory: Trajectory) -> None:
    """Creates a professional graph of the rocket's trajectory."""

    angle = radians(trajectory.launch_angle)

    horizontal_velocity = trajectory.velocity * cos(angle)
    vertical_velocity = trajectory.velocity * sin(angle)

    distances = []
    heights = []

    # Calculate 101 points along the rocket's path.
    for step in range(101):
        time = trajectory.flight_time * step / 100

        height = (
            trajectory.starting_height
            + vertical_velocity * time
            - 0.5 * GRAVITY * time ** 2
        )

        distance = horizontal_velocity * time

        distances.append(distance)
        heights.append(height)

    # Create the graph.
    plt.figure(figsize=(9, 5))

    plt.plot(
        distances,
        heights,
        linewidth=3,
        label="Rocket Trajectory"
    )

    # Mark the launch point.
    plt.scatter(
        [0],
        [trajectory.starting_height],
        color="green",
        s=80,
        label="Launch Point",
        zorder=3
    )

    # Mark the landing point.
    plt.scatter(
        [trajectory.horizontal_distance],
        [0],
        color="red",
        s=80,
        label="Landing Point",
        zorder=3
    )

    # Calculate the location of maximum height.
    highest_distance = (
        horizontal_velocity * vertical_velocity / GRAVITY
    )

    # Mark the maximum height.
    plt.scatter(
        [highest_distance],
        [trajectory.maximum_height],
        color="orange",
        s=100,
        label="Maximum Height",
        zorder=3
    )

    plt.annotate(
        "Maximum Height: "
        + str(round(trajectory.maximum_height, 2))
        + " m",
        (highest_distance, trajectory.maximum_height),
        xytext=(10, 15),
        textcoords="offset points"
    )

    # Add graph titles and labels.
    plt.title("Rocket Trajectory", fontsize=16)
    plt.xlabel("Horizontal Distance (meters)")
    plt.ylabel("Height (meters)")

    # Make the graph easier to read.
    plt.xlim(0, max(trajectory.horizontal_distance * 1.1, 1))
    plt.ylim(0, max(trajectory.maximum_height * 1.2, 1))

    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()


@route
def index(
    state: State,
    velocity: str = "",
    starting_height: str = "",
    launch_angle: str = ""
) -> Page:
    """Displays the main landing page."""

    return Page(state, [
        Header("ROCKET TRAJECTORY ESTIMATOR"),

        Text("Explore the science of rocket motion and projectile physics."),

        Text(""),
        Header("Welcome!", 2),

        Text(
            "This educational calculator allows you to explore "
            "how velocity, starting height, and launch angle "
            "affect the path of a rocket."
        ),

        Text(""),

        Header("What Can You Calculate?", 3),

        Text("• Maximum Height - How high the rocket travels"),
        Text("• Flight Time - How long the rocket stays in the air"),
        Text("• Horizontal Distance - How far the rocket travels"),

        Text(""),

        Header("How to Get Started", 3),

        Text(
            "Select Start Calculator to enter your rocket's "
            "initial velocity, starting height, and launch angle. "
            "Your results and trajectory graph will appear "
            "after the calculation."
        ),

        Text(""),

        Button("Start Calculator", "input_page"),

        Text(""),

        Button("View Calculation History", "history_page"),

        Text(""),

        Button("About This Website", "about_page"),

        Text(""),

        Text(
            "This simulator assumes constant gravity and no air resistance. "
            "It is intended for educational purposes only, "
            "not for real rocket launches."
        )
    ])

@route
def input_page(state: State) -> Page:
    """Allows the user to enter rocket measurements."""

    return Page(state, [
        Div(
            Text("Initial Velocity (meters per second):"),
            TextBox("velocity", state.velocity),
            Text("Enter a decimal number (float), such as 30.0."),
            Text("Do not enter words or units such as m/s."),
            style_margin="15px"
        ),

        Div(
            Text("Starting Height (meters):"),
            TextBox("starting_height", state.starting_height),
            Text("Enter a decimal number (float), such as 2.0."),
            Text("Do not enter words or units such as meters."),
            style_margin="15px"
        ),

        Div(
            Text("Launch Angle (degrees):"),
            TextBox("launch_angle", state.launch_angle),
            Text("Enter a decimal number (float), such as 45.0."),
            Text("Do not enter words or units such as degrees."),
            style_margin="15px"
        ),


        Div(
            Button("Calculate Trajectory", "calculate_trajectory"),
            style_margin="15px"
        )
    ])



def validate_inputs(
    velocity: str,
    starting_height: str,
    launch_angle: str
) -> tuple[float, float, float]:
    """Converts the inputs to numbers and raises an error if they are invalid."""

    try:
        velocity_number = float(velocity)
        height_number = float(starting_height)
        angle_number = float(launch_angle)
    except ValueError:
        raise ValueError("Please fill in all three boxes with numbers.")

    if velocity_number <= 0:
        raise ValueError("Velocity must be greater than zero.")

    if height_number < 0:
        raise ValueError("Starting height cannot be negative.")

    if angle_number < 0 or angle_number > 90:
        raise ValueError("Angle must be between 0 and 90 degrees.")

    if angle_number == 0 and height_number == 0:
        raise ValueError("Use a positive launch angle or starting height.")

    return velocity_number, height_number, angle_number


@route
def calculate_trajectory(
    state: State,
    velocity: str,
    starting_height: str,
    launch_angle: str
) -> Page:
    """Validates inputs, calculates the trajectory, and saves the result."""

    # Validate and convert the user's inputs.
    try:
        velocity_number, height_number, angle_number = validate_inputs(
            velocity,
            starting_height,
            launch_angle
        )
    except ValueError as error:
        state.message = str(error)
        return Page(state, [
            Text(state.message),
            Button("Try Again", "input_page"),
            Button("Return Home", "index")
        ])

    # Save the user's inputs.
    state.velocity = velocity
    state.starting_height = starting_height
    state.launch_angle = launch_angle

    # Calculate the rocket's trajectory.
    result = calculate_values(
        velocity_number,
        height_number,
        angle_number
    )

    # Save the calculation in the history.
    state.saved_trajectories.append(result)

    state.message = "Your rocket calculation was successful!"

    return results_page(state)


@route
def results_page(state: State) -> Page:
    """Displays the rocket calculation and trajectory graph."""

    if len(state.saved_trajectories) == 0:
        return Page(state, [
            Text("No calculations have been completed."),
            Button("Start Calculator", "input_page"),
            Button("Return Home", "index")
        ])

    result = state.saved_trajectories[-1]

    # Draw the rocket trajectory graph.
    draw_graph(result)

    return Page(state, [
        Header("ROCKET TRAJECTORY RESULTS"),
        Text(state.message),

        Div(
            Header("Rocket Flight Summary", 3),

            Div(
                Text("Initial Velocity:"),
                Text(format_sig_figs(result.velocity) + " m/s"),
                style_margin="10px"
            ),

            Div(
                Text("Starting Height:"),
                Text(format_sig_figs(result.starting_height) + " m"),
                style_margin="10px"
            ),

            Div(
                Text("Launch Angle:"),
                Text(format_sig_figs(result.launch_angle) + " degrees"),
                style_margin="10px"
            ),

            Div(
                Text("Maximum Height:"),
                Text(format_sig_figs(result.maximum_height) + " m"),
                style_margin="10px"
            ),

            Div(
                Text("Flight Time:"),
                Text(format_sig_figs(result.flight_time) + " seconds"),
                style_margin="10px"
            ),

            Div(
                Text("Horizontal Distance:"),
                Text(format_sig_figs(result.horizontal_distance) + " m"),
                style_margin="10px"
            ),

            style_border="2px solid #4141a0",
            style_border_radius="12px",
            style_padding="20px",
            style_margin="15px",
            style_background_color="#f3f4fa"
        ),

        Header("ROCKET TRAJECTORY GRAPH"),
        MatPlotLibPlot(),

        Button("Calculate Another Rocket", "input_page"),
        Button("View History", "history_page"),
        Button("Return Home", "index")
    ])






@route
def history_page(state: State) -> Page:
    """Displays the user's previous rocket calculations."""

    history = [
        Header("CALCULATION HISTORY"),
        Text("Review your previously calculated rocket trajectories.")
    ]

    # Check whether the user has saved calculations.
    if len(state.saved_trajectories) == 0:
        history.append(
            Div(
                Text("No saved calculations yet."),
                style_background_color="#f0f4f8",
                style_padding="20px",
                style_border_radius="10px",
                style_margin="15px"
            )
        )

    else:
        # Display each saved rocket calculation.
        for number, trajectory in enumerate(
            state.saved_trajectories
        ):
            history.append(
                Div(
                    Header("Calculation " + str(number + 1), 3),

                    Div(
                        Text("Initial Velocity:"),
                        Text(format_sig_figs(trajectory.velocity) + " m/s"),
                        style_margin="10px"
                    ),

                    Div(
                        Text("Starting Height:"),
                        Text(format_sig_figs(trajectory.starting_height) + " m"),
                        style_margin="10px"
                    ),

                    Div(
                        Text("Launch Angle:"),
                        Text(format_sig_figs(trajectory.launch_angle) + " degrees"),
                        style_margin="10px"
                    ),

                    Div(
                        Text("Maximum Height:"),
                        Text(format_sig_figs(trajectory.maximum_height) + " m"),
                        style_margin="10px"
                    ),

                    Div(
                        Text("Flight Time:"),
                        Text(format_sig_figs(trajectory.flight_time) + " seconds"),
                        style_margin="10px"
                    ),

                    Div(
                        Text("Horizontal Distance:"),
                        Text(format_sig_figs(trajectory.horizontal_distance) + " m"),
                        style_margin="10px"
                    ),

                    style_border="2px solid #4141a0",
                    style_border_radius="12px",
                    style_padding="18px",
                    style_margin="15px",
                    style_background_color="#f3f4fa"
                )
            )

                    

    history.append(
        Button("Calculate Another Rocket", "input_page")
    )
    history.append(Button("Clear History", "clear_history"))
    history.append(Button("Return Home", "index"))

    return Page(state, history)

@route
def clear_history(state: State) -> Page:
    """Clears all saved rocket calculations."""

    state.saved_trajectories.clear()
    state.message = "Your calculation history has been cleared."

    return Page(state, [
        Text(state.message),
        Button("Calculate Again", "input_page"),
        Button("Return Home", "index")
    ])


@route
def about_page(state: State) -> Page:
    """Explains the purpose and scientific assumptions of the website."""

    return Page(state, [
        Header("ABOUT THE ROCKET TRAJECTORY ESTIMATOR"),

        Text("Learn about the purpose and science behind this calculator."),

        Div(
            Header("Website Purpose", 3),
            Text(
                "This website is an educational projectile motion "
                "calculator designed to help users explore rocket motion."
            ),
            style_border="2px solid #4141a0",
            style_border_radius="12px",
            style_padding="18px",
            style_margin="15px",
            style_background_color="#f3f4fa"
        ),

        Div(
            Header("How It Works", 3),
            Text(
                "Users enter an initial velocity, starting height, "
                "and launch angle. The program uses physics equations "
                "to calculate maximum height, flight time, "
                "and horizontal distance."
            ),
            style_border="2px solid #4141a0",
            style_border_radius="12px",
            style_padding="18px",
            style_margin="15px",
            style_background_color="#f3f4fa"
        ),

        Div(
            Header("Physics Assumptions", 3),
            Text(
                "The calculator assumes constant gravity "
                "and no air resistance."
            ),
            style_border="2px solid #4141a0",
            style_border_radius="12px",
            style_padding="18px",
            style_margin="15px",
            style_background_color="#f3f4fa"
        ),

        Div(
            Header("Important Note", 3),
            Text(
                "This website is designed for educational "
                "and entertainment purposes only. "
                "It is not intended for real rocket launches."
            ),
            style_border="2px solid #4141a0",
            style_border_radius="12px",
            style_padding="18px",
            style_margin="15px",
            style_background_color="#f3f4fa"
        ),

        Button("Start Calculator", "input_page"),
        Button("Return Home", "index")
    ])



# Test the calculation function.
def test_calculate_values() -> None:
    """Checks the accuracy of the projectile calculations."""

    result = calculate_values(30.0, 0.0, 45.0)

    assert abs(result.maximum_height - 22.94) < 0.05
    assert abs(result.flight_time - 4.32) < 0.05
    assert abs(result.horizontal_distance - 91.74) < 0.1
    

# Test the calculation route with valid inputs.
def test_calculate_trajectory_valid() -> None:
    """Checks that valid inputs create and save a trajectory."""

    state = State()

    calculate_trajectory(state, "30.0", "0.0", "45.0")

    assert len(state.saved_trajectories) == 1
    assert state.saved_trajectories[0].velocity == 30.0
    assert state.saved_trajectories[0].launch_angle == 45.0
    assert state.message == "Your rocket calculation was successful!"


# Test the calculation route with invalid inputs.
def test_calculate_trajectory_invalid() -> None:
    """Checks that invalid text inputs do not save a trajectory."""

    state = State()

    calculate_trajectory(state, "abc", "0.0", "45.0")

    assert len(state.saved_trajectories) == 0
    assert state.message == "Please fill in all three boxes with numbers."


# Test the calculation route with a negative velocity.
def test_calculate_trajectory_negative_velocity() -> None:
    """Checks that negative velocity is rejected."""

    state = State()

    calculate_trajectory(state, "-5.0", "0.0", "45.0")

    assert len(state.saved_trajectories) == 0
    assert state.message == "Velocity must be greater than zero."


# Test the calculation route with a negative starting height.
def test_calculate_trajectory_negative_height() -> None:
    """Checks that a negative starting height is rejected."""

    state = State()

    calculate_trajectory(state, "30.0", "-2.0", "45.0")

    assert len(state.saved_trajectories) == 0
    assert state.message == "Starting height cannot be negative."


# Test the calculation route with an angle above 90 degrees.
def test_calculate_trajectory_angle_too_high() -> None:
    """Checks that launch angles above 90 degrees are rejected."""

    state = State()

    calculate_trajectory(state, "30.0", "0.0", "100.0")

    assert len(state.saved_trajectories) == 0
    assert state.message == "Angle must be between 0 and 90 degrees."


# Test the calculation route with an angle below 0 degrees.
def test_calculate_trajectory_angle_too_low() -> None:
    """Checks that negative launch angles are rejected."""

    state = State()

    calculate_trajectory(state, "30.0", "0.0", "-10.0")

    assert len(state.saved_trajectories) == 0
    assert state.message == "Angle must be between 0 and 90 degrees."


# Test the calculation route with empty inputs.
def test_calculate_trajectory_empty_inputs() -> None:
    """Checks that empty input boxes are rejected."""

    state = State()

    calculate_trajectory(state, "", "", "")

    assert len(state.saved_trajectories) == 0
    assert state.message == "Please fill in all three boxes with numbers."


# Test the calculation route with zero velocity.
def test_calculate_trajectory_zero_velocity() -> None:
    """Checks that zero velocity is rejected."""

    state = State()

    calculate_trajectory(state, "0.0", "0.0", "45.0")

    assert len(state.saved_trajectories) == 0
    assert state.message == "Velocity must be greater than zero."


# Test the results page when no calculation exists.
def test_results_page_empty() -> None:
    """Checks that the results page handles an empty history."""

    state = State()

    results_page(state)

    assert len(state.saved_trajectories) == 0


# Test the results page with a saved calculation.
def test_results_page_with_result() -> None:
    """Checks that the results page displays a saved trajectory."""

    state = State()

    result = calculate_values(30.0, 0.0, 45.0)
    state.saved_trajectories.append(result)

    results_page(state)

    assert len(state.saved_trajectories) == 1
    assert state.saved_trajectories[0].velocity == 30.0


# Test the history page when no calculations are saved.
def test_history_page_empty() -> None:
    """Checks that the history page works with no saved results."""

    state = State()

    history_page(state)

    assert len(state.saved_trajectories) == 0


# Test the history page with saved calculations.
def test_history_page_with_results() -> None:
    """Checks that multiple calculations can be displayed in history."""

    state = State()

    first = calculate_values(30.0, 0.0, 45.0)
    second = calculate_values(20.0, 2.0, 30.0)

    state.saved_trajectories.append(first)
    state.saved_trajectories.append(second)

    history_page(state)

    assert len(state.saved_trajectories) == 2
    assert state.saved_trajectories[0].velocity == 30.0
    assert state.saved_trajectories[1].velocity == 20.0


# Test the clear history route.
def test_clear_history() -> None:
    """Checks that the clear history route removes saved calculations."""

    state = State()

    state.saved_trajectories.append(
        calculate_values(30.0, 0.0, 45.0)
    )

    clear_history(state)

    assert len(state.saved_trajectories) == 0
    assert state.message == "Your calculation history has been cleared."


# Test the input page.
def test_input_page() -> None:
    """Checks that the input page can be created."""

    state = State()

    input_page(state)

    assert state.velocity == ""
    assert state.starting_height == ""
    assert state.launch_angle == ""


# Test the about page.
def test_about_page() -> None:
    """Checks that the about page can be created."""

    state = State()

    about_page(state)

    assert len(state.saved_trajectories) == 0


# Test the home page.
def test_index() -> None:
    """Checks that the home page can be created."""

    state = State()

    index(state)

    assert len(state.saved_trajectories) == 0


# Run all tests.
test_calculate_values()
test_calculate_trajectory_valid()
test_calculate_trajectory_invalid()
test_calculate_trajectory_negative_velocity()
test_calculate_trajectory_negative_height()
test_calculate_trajectory_angle_too_high()
test_calculate_trajectory_angle_too_low()
test_calculate_trajectory_empty_inputs()
test_calculate_trajectory_zero_velocity()
test_results_page_empty()
test_results_page_with_result()
test_history_page_empty()
test_history_page_with_results()
test_clear_history()
test_input_page()
test_about_page()
test_index()

# Start the website.

start_server(State())
