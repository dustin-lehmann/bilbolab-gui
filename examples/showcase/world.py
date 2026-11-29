"""
The simulated world of the showcase: one small robot in a 4 m x 3 m testbed with obstacles.

No GUI code in here, and nothing but the standard library: a path planner (RRT with optional shortening), a robot
that drives like a differential-drive robot and pitches like a balancing one, and the mission around it (goals,
stops, patrol, joystick). It is a stand-in for whatever your own system is; the GUI pages only talk to the
attributes and methods of ``World``.
"""

import dataclasses
import math
import random
import threading
import time

HALF_X = 2.0  # the testbed reaches from -HALF_X to HALF_X [m]
HALF_Y = 1.5
ROBOT_RADIUS = 0.09  # [m]
HOME = (-1.6, -1.1, math.pi / 4)  # x, y, heading


@dataclasses.dataclass
class RobotSettings:
    """Settings of the simulated robot and the planner. The parameter table on the Tuning page edits these."""
    max_speed: float = dataclasses.field(default=0.7, metadata={
        'min': 0.2, 'max': 1.5, 'unit': 'm/s', 'label': 'max speed', 'help': 'Top speed on a path and by joystick.'})
    max_accel: float = dataclasses.field(default=1.2, metadata={
        'min': 0.3, 'max': 3.0, 'unit': 'm/s²', 'label': 'max acceleration',
        'help': 'How fast the speed may change. More acceleration means more pitch.'})
    max_turn: float = dataclasses.field(default=3.0, metadata={
        'min': 1.0, 'max': 6.0, 'unit': 'rad/s', 'label': 'max yaw rate'})
    lookahead: float = dataclasses.field(default=0.18, metadata={
        'min': 0.08, 'max': 0.5, 'unit': 'm', 'help': 'How far ahead on the path the robot aims.'})
    lean: float = dataclasses.field(default=0.1, metadata={
        'min': 0.0, 'max': 0.3, 'unit': 'rad·s²/m', 'help': 'How much the robot pitches per unit of acceleration.'})
    clearance: float = dataclasses.field(default=0.15, metadata={
        'min': 0.1, 'max': 0.3, 'unit': 'm', 'help': 'Distance the planner keeps from obstacles.'})
    shorten: bool = dataclasses.field(default=True, metadata={
        'label': 'shorten paths', 'help': 'Cut corners of the path the planner found, where that is free.'})


@dataclasses.dataclass
class Obstacle:
    id: str
    kind: str  # 'box' or 'circle'
    x: float = 0.0
    y: float = 0.0
    width: float = 0.0  # box only
    height: float = 0.0  # box only
    psi: float = 0.0  # box only
    radius: float = 0.0  # circle only

    def distance(self, px: float, py: float) -> float:
        """Distance from a point to the surface (negative inside)."""
        if self.kind == 'circle':
            return math.hypot(px - self.x, py - self.y) - self.radius
        c, s = math.cos(-self.psi), math.sin(-self.psi)
        lx = c * (px - self.x) - s * (py - self.y)
        ly = s * (px - self.x) + c * (py - self.y)
        dx, dy = abs(lx) - self.width / 2, abs(ly) - self.height / 2
        return math.hypot(max(dx, 0.0), max(dy, 0.0)) + min(max(dx, dy), 0.0)


def _wrap(angle: float) -> float:
    return math.atan2(math.sin(angle), math.cos(angle))


def _clamp(value: float, limit: float) -> float:
    return max(-limit, min(limit, value))


class World:
    """Robot, obstacles, planner and mission. `step()` advances it; everything else may be called from any thread."""

    MODES = ('idle', 'planning', 'driving', 'arrived', 'manual', 'blocked')

    def __init__(self):
        self.settings = RobotSettings()
        self.obstacles = [
            Obstacle('box_a', 'box', -0.5, 0.35, 0.3, 1.3, 0.0),
            Obstacle('box_b', 'box', 0.75, -0.6, 1.0, 0.25, 0.5),
            Obstacle('box_c', 'box', 1.2, 0.75, 0.5, 0.3, -0.3),
            Obstacle('pillar_a', 'circle', -1.1, -0.45, radius=0.22),
            Obstacle('pillar_b', 'circle', 0.35, 0.95, radius=0.16),
        ]
        # robot state; plain attributes so that widgets can be bound to them
        self.x, self.y, self.psi = HOME
        self.v = 0.0  # forward speed [m/s]
        self.w = 0.0  # yaw rate [rad/s]
        self.theta = 0.0  # pitch [rad]
        self.theta_dot = 0.0
        self.v_ref = 0.0
        self.w_ref = 0.0
        self.pitch_deg = 0.0
        self.voltage = 16.6
        self.odometer = 0.0

        self.mode = 'idle'
        self.patrol = False
        self.goal = None  # (x, y) or None
        self.queue = []  # goals after the current one
        self.path = []  # [(x, y)]
        self.tree = []  # [((x, y), (x, y))] edges the planner explored
        self.path_length = 0.0
        self.remaining = 0.0
        self.plan_time = 0.0
        self.goals_reached = 0
        self.bumps = 0

        self._cumulative = []
        self._index = 0
        self._manual = (0.0, 0.0)
        self._manual_time = 0.0
        self._arrived_time = 0.0
        self._bump_time = 0.0
        self._lock = threading.Lock()
        self._plan_id = 0

        # listeners: on_mode(mode), on_plan(), on_obstacles(), on_message(text, level)
        self.on_mode, self.on_plan, self.on_obstacles, self.on_message = [], [], [], []

    # === geometry =====================================================================================================
    def is_free(self, x: float, y: float, margin: float = ROBOT_RADIUS) -> bool:
        if abs(x) > HALF_X - margin or abs(y) > HALF_Y - margin:
            return False
        return all(obstacle.distance(x, y) > margin for obstacle in self.obstacles)

    def segment_free(self, a, b, margin: float) -> bool:
        steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.03))
        return all(self.is_free(a[0] + (b[0] - a[0]) * i / steps, a[1] + (b[1] - a[1]) * i / steps, margin)
                   for i in range(steps + 1))

    def random_free_point(self, margin: float = 0.3):
        for _ in range(200):
            x = random.uniform(-HALF_X + margin, HALF_X - margin)
            y = random.uniform(-HALF_Y + margin, HALF_Y - margin)
            if self.is_free(x, y, margin) and math.hypot(x - self.x, y - self.y) > 1.0:
                return x, y
        return HOME[0], HOME[1]

    # === commands =====================================================================================================
    def go_to(self, x: float, y: float, keep_queue: bool = False) -> bool:
        """Plan a path to (x, y) and drive it. Returns False when the point is not reachable."""
        if not self.is_free(x, y, ROBOT_RADIUS):
            self._say(f'({x:.2f}, {y:.2f}) is not reachable: too close to an obstacle or a wall', 'rejected')
            return False
        if not keep_queue:
            self.queue = []
        self.goal = (x, y)
        self._set_mode('planning')
        self._plan_id += 1
        threading.Thread(target=self._plan, args=(self._plan_id, (x, y)), daemon=True).start()
        return True

    def queue_goal(self, x: float, y: float) -> bool:
        """Add a stop after the current goal."""
        if not self.is_free(x, y, ROBOT_RADIUS):
            self._say(f'({x:.2f}, {y:.2f}) is not reachable: too close to an obstacle or a wall', 'rejected')
            return False
        if self.mode in ('driving', 'planning'):
            self.queue.append((x, y))
            self._notify(self.on_plan)
            return True
        return self.go_to(x, y)

    def stop(self):
        self._plan_id += 1  # a plan that is still being computed is dropped
        self.patrol = False
        self.queue = []
        self._clear_path()
        self._set_mode('idle')

    def go_home(self):
        self.go_to(HOME[0], HOME[1])

    def reset(self):
        """Put the robot back on its start position."""
        self.stop()
        self.x, self.y, self.psi = HOME
        self.v = self.w = self.theta = self.theta_dot = self.v_ref = self.w_ref = 0.0
        self._say('Robot put back on its start position')

    def set_patrol(self, on: bool):
        self.patrol = bool(on)
        if self.patrol and self.mode in ('idle', 'arrived', 'blocked'):
            self.go_to(*self.random_free_point())

    def drive_manual(self, forward: float, turn: float):
        """Joystick input, both in -1..1. Any deflection takes over from the mission."""
        forward = 0.0 if abs(forward) < 0.02 else max(-1.0, min(1.0, forward))
        turn = 0.0 if abs(turn) < 0.02 else max(-1.0, min(1.0, turn))
        self._manual = (forward, turn)
        if forward or turn:
            self._manual_time = time.time()
            if self.mode != 'manual':
                self._plan_id += 1
                self.patrol = False
                self.queue = []
                self._clear_path()
                self._set_mode('manual')

    def shuffle_obstacles(self):
        """Move every obstacle to a new random place. The current goal is planned again."""
        placed = []
        for obstacle in self.obstacles:
            reach = max(obstacle.width, obstacle.height) / 2 if obstacle.kind == 'box' else obstacle.radius
            for _ in range(300):
                x = random.uniform(-HALF_X + reach + 0.25, HALF_X - reach - 0.25)
                y = random.uniform(-HALF_Y + reach + 0.25, HALF_Y - reach - 0.25)
                if math.hypot(x - self.x, y - self.y) < reach + 0.4:
                    continue
                if any(math.hypot(x - ox, oy - y) < reach + other + 0.35 for ox, oy, other in placed):
                    continue
                obstacle.x, obstacle.y = x, y
                obstacle.psi = random.uniform(-math.pi / 2, math.pi / 2) if obstacle.kind == 'box' else 0.0
                break
            placed.append((obstacle.x, obstacle.y, reach))
        self._notify(self.on_obstacles)
        self._say('Obstacles moved')
        if self.mode in ('driving', 'planning') and self.goal is not None:
            self.go_to(*self.goal, keep_queue=True)

    # === planning: a rapidly exploring random tree ====================================================================
    def _rrt(self, start, goal, margin: float):
        """Returns (path, tree edges) or (None, tree edges)."""
        nodes, parents, edges = [start], [-1], []
        step = 0.22
        for iteration in range(2500):
            sample = goal if random.random() < 0.15 else (random.uniform(-HALF_X, HALF_X),
                                                          random.uniform(-HALF_Y, HALF_Y))
            nearest = min(range(len(nodes)), key=lambda i: (nodes[i][0] - sample[0]) ** 2
                                                           + (nodes[i][1] - sample[1]) ** 2)
            base = nodes[nearest]
            distance = math.hypot(sample[0] - base[0], sample[1] - base[1])
            if distance < 1e-6:
                continue
            reach = min(step, distance)
            new = (base[0] + (sample[0] - base[0]) * reach / distance,
                   base[1] + (sample[1] - base[1]) * reach / distance)
            # the robot may stand closer to an obstacle than the planner likes (after driving by hand or a bump):
            # the first step away from it only has to be collision-free
            if not self.segment_free(base, new, ROBOT_RADIUS + 0.005 if nearest == 0 else margin):
                continue
            nodes.append(new)
            parents.append(nearest)
            edges.append((base, new))
            if math.hypot(new[0] - goal[0], new[1] - goal[1]) < step and self.segment_free(new, goal, margin):
                path, index = [goal], len(nodes) - 1
                while index >= 0:
                    path.append(nodes[index])
                    index = parents[index]
                return path[::-1], edges
        return None, edges

    def _shorten(self, path, margin: float):
        """Replace stretches of the path by straight lines where those are free."""
        path = list(path)
        for _ in range(120):
            if len(path) < 3:
                break
            i = random.randrange(0, len(path) - 2)
            j = random.randrange(i + 2, len(path))
            if self.segment_free(path[i], path[j], margin):
                path = path[:i + 1] + path[j:]
        return path

    def _smooth(self, path, margin: float, spacing: float = 0.02):
        """Round the corners (corner cutting), then points every `spacing` metres."""
        for _ in range(4):
            rounded = [path[0]]
            for a, b in zip(path, path[1:]):
                rounded.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
                rounded.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
            rounded.append(path[-1])
            # a cut corner lies on the inside of the bend, which may be where the obstacle is: keep the cut only
            # while the path stays clear
            if not all(self.segment_free(a, b, margin - 0.03) for a, b in zip(rounded[1:], rounded[2:])):
                break
            path = rounded
        dense = [path[0]]
        for a, b in zip(path, path[1:]):
            length = math.hypot(b[0] - a[0], b[1] - a[1])
            for k in range(1, max(1, int(length / spacing)) + 1):
                t = k / max(1, int(length / spacing))
                dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return dense

    def _plan(self, plan_id: int, goal):
        started = time.time()
        start = (self.x, self.y)
        path, edges = None, []
        # near an obstacle (after driving by hand) the full clearance may not fit: try smaller ones as well
        used = self.settings.clearance
        for margin in (self.settings.clearance, 0.12, ROBOT_RADIUS + 0.01):
            if not self.is_free(goal[0], goal[1], margin):
                continue
            used = margin
            path, edges = self._rrt(start, goal, margin)
            if path is not None:
                if self.settings.shorten:
                    path = self._shorten(path, margin)
                break
        if plan_id != self._plan_id:
            return  # stopped or replaced while planning
        if path is None:
            self._clear_path()
            self._set_mode('blocked')
            self._say(f'No path to ({goal[0]:.2f}, {goal[1]:.2f})', 'warning')
            return

        path = self._smooth(path, used)
        cumulative = [0.0]
        for (ax, ay), (bx, by) in zip(path, path[1:]):
            cumulative.append(cumulative[-1] + math.hypot(bx - ax, by - ay))
        with self._lock:
            self.path, self._cumulative, self._index = path, cumulative, 0
            self.tree = edges
            self.path_length = self.remaining = cumulative[-1]
            self.plan_time = time.time() - started
        self._notify(self.on_plan)
        self._set_mode('driving')
        self._say(f'Path to ({goal[0]:.2f}, {goal[1]:.2f}): {self.path_length:.2f} m, {len(edges)} tree edges, '
                  f'planned in {self.plan_time * 1000:.0f} ms')

    def _clear_path(self):
        with self._lock:
            self.path, self.tree, self._cumulative, self._index = [], [], [], 0
            self.path_length = self.remaining = 0.0
            self.goal = None
        self._notify(self.on_plan)

    # === simulation ===================================================================================================
    def step(self, dt: float):
        settings = self.settings
        v_ref = w_ref = 0.0
        if self.mode == 'driving':
            v_ref, w_ref = self._pursuit()
        elif self.mode == 'manual':
            forward, turn = self._manual
            v_ref, w_ref = forward * settings.max_speed, -turn * settings.max_turn
            released = self._manual == (0.0, 0.0) or time.time() - self._manual_time > 30
            if released and time.time() - self._manual_time > 0.6 and abs(self.v) < 0.02 and abs(self.w) < 0.05:
                self._set_mode('idle')
        elif self.mode == 'arrived' and time.time() - self._arrived_time > 1.0:
            if self.queue:
                self.go_to(*self.queue.pop(0), keep_queue=True)
            elif self.patrol:
                self.go_to(*self.random_free_point())

        # the speed follows its command with limited acceleration, the yaw rate with a short lag
        accel = _clamp((v_ref - self.v) / dt, settings.max_accel)
        self.v += accel * dt
        self.w += (w_ref - self.w) * min(1.0, 14.0 * dt)
        self.psi = _wrap(self.psi + self.w * dt)
        nx = self.x + self.v * math.cos(self.psi) * dt
        ny = self.y + self.v * math.sin(self.psi) * dt
        if self.is_free(nx, ny):
            self.odometer += math.hypot(nx - self.x, ny - self.y)
            self.x, self.y = nx, ny
        else:  # bumped into something: stop, and bounce the pitch
            if abs(self.v) > 0.15 and time.time() - self._bump_time > 1.0:
                self._bump_time = time.time()
                self.bumps += 1
                self.theta_dot += 4.0 * self.v
                self._say('Bump', 'warning')
            # step back a little, so that the robot is not left touching what it hit
            back = 0.03 if self.v > 0 else -0.03
            bx, by = self.x - back * math.cos(self.psi), self.y - back * math.sin(self.psi)
            if self.is_free(bx, by):
                self.x, self.y = bx, by
            accel, self.v = 0.0, 0.0
            if self.mode == 'driving' and self.goal is not None:
                self.go_to(*self.goal, keep_queue=True)

        # pitch: a damped spring around the lean that the acceleration asks for, as a balancing robot shows it
        natural, damping = 9.0, 0.45
        theta_ref = settings.lean * accel
        self.theta_dot += (natural ** 2 * (theta_ref - self.theta) - 2 * damping * natural * self.theta_dot) * dt
        self.theta = _clamp(self.theta + self.theta_dot * dt, 0.7)

        self.v_ref, self.w_ref = v_ref, w_ref
        self.pitch_deg = math.degrees(self.theta)
        self.voltage = max(14.6, self.voltage - 0.00002 * (1 + 4 * abs(self.v)))

    def _pursuit(self):
        """Pure pursuit on the current path, slower in curves. Returns (speed, yaw rate)."""
        settings = self.settings
        with self._lock:
            path, cumulative = self.path, self._cumulative
            if len(path) < 2:
                return 0.0, 0.0
            # closest path point, searching forward only
            best, best_distance = self._index, float('inf')
            for i in range(self._index, min(len(path), self._index + 60)):
                distance = math.hypot(path[i][0] - self.x, path[i][1] - self.y)
                if distance < best_distance:
                    best, best_distance = i, distance
            self._index = best
            self.remaining = cumulative[-1] - cumulative[best]
            lookahead = max(0.06, settings.lookahead * max(0.4, abs(self.v) / settings.max_speed))
            target = path[-1]
            for i in range(best, len(path)):
                if cumulative[i] - cumulative[best] >= lookahead:
                    target = path[i]
                    break
        to_goal = math.hypot(path[-1][0] - self.x, path[-1][1] - self.y)
        if to_goal < 0.02 or (self.remaining < 0.02 and to_goal < 0.06):
            self.goals_reached += 1
            self._arrived_time = time.time()
            self.remaining = 0.0
            self._set_mode('arrived')
            return 0.0, 0.0
        dx, dy = target[0] - self.x, target[1] - self.y
        reach = math.hypot(dx, dy)
        alpha = _wrap(math.atan2(dy, dx) - self.psi)
        curvature = 2.0 * math.sin(alpha) / max(reach, 0.03)
        # brake in time for the goal, slow down in curves, turn on the spot when the path starts behind the robot
        speed = min(settings.max_speed, math.sqrt(2 * 0.7 * settings.max_accel * max(self.remaining, 0.0)) + 0.04)
        speed = min(speed, math.sqrt(0.6 / max(abs(curvature), 1e-6)))
        speed *= max(0.0, min(1.0, (math.cos(alpha) - 0.3) / 0.55))
        if abs(alpha) > 1.0:
            return 0.0, _clamp(3.0 * alpha, settings.max_turn)
        return speed, _clamp(max(speed, 0.08) * curvature, settings.max_turn)

    # === helpers ======================================================================================================
    def _set_mode(self, mode: str):
        if mode != self.mode:
            self.mode = mode
            self._notify(self.on_mode, mode)

    def _say(self, text: str, level: str = 'info'):
        self._notify(self.on_message, text, level)

    @staticmethod
    def _notify(listeners, *args):
        for listener in listeners:
            listener(*args)
