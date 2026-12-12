def get_mrt_schedule(station: str) -> dict:
    """Returns upcoming MRT train arrival estimates and crowd status for Jurong East, Clementi, or Buona Vista."""
    station_key = station.strip().lower()
    schedules = {
        "jurong east": {
            "station": "Jurong East (EW24/NS1)",
            "crowd_level": "High",
            "platform_bc_eastbound_next_train_mins": 9,
            "standing_capacity": "Limited Standing",
            "notes": "Heavy crowding on East-West Line platforms; bridging bus queues active.",
        },
        "clementi": {
            "station": "Clementi (EW23)",
            "crowd_level": "Moderate-High",
            "platform_b_eastbound_next_train_mins": 11,
            "standing_capacity": "Moderate Standing",
            "notes": "Eastbound trains delayed due to upstream track point fault.",
        },
        "buona vista": {
            "station": "Buona Vista (EW21/CC22)",
            "crowd_level": "Moderate",
            "platform_b_eastbound_next_train_mins": 6,
            "standing_capacity": "Available",
            "notes": "Circle Line interchange operating normally; bridging bus drop-off at Exit C (Bus Stop 11361).",
        },
    }
    return schedules.get(
        station_key,
        {
            "station": station,
            "crowd_level": "Unknown",
            "notes": "Schedule data is configured for Jurong East, Clementi, and Buona Vista.",
        },
    )


def get_live_incidents(corridor: str = "EWL") -> dict:
    """Returns active MRT service incidents and free bus activations."""
    return {
        "corridor": corridor,
        "active_incident": "Track point fault between Jurong East (EW24) and Buona Vista (EW21)",
        "delay_minutes": 15,
        "free_bridging_bus": True,
        "free_regular_bus": True,
        "bridging_pickup": "Exit B pick-up point on Venture Avenue",
        "bridging_dropoff": "Buona Vista Stn Exit C (Bus Stop 11361)",
    }


def compute_alternative_route(origin: str, destination: str) -> dict:
    """Computes alternative MRT and bus routes between stations along the Jurong East - Buona Vista corridor."""
    return {
        "origin": origin,
        "destination": destination,
        "options": [
            {
                "mode": "Free SMRT Bridging Bus",
                "estimated_mins": 24,
                "fare_sgd": 0.0,
                "boarding": "Exit B pick-up point on Venture Avenue",
                "dropoff": "Buona Vista Stn Exit C (Bus Stop 11361)",
                "stops": ["Jurong East", "Clementi (EW23)", "Dover (EW22)", "Buona Vista (EW21)"],
            },
            {
                "mode": "Direct Public Trunk Bus 105 (Free Fare Waiver)",
                "estimated_mins": 27,
                "fare_sgd": 0.0,
                "boarding": "Jurong East Bus Interchange",
                "dropoff": "Buona Vista Stn Exit C (Bus Stop 11361)",
                "notes": "Runs along Commonwealth Ave West with free bus fare waiver active.",
            },
            {
                "mode": "East-West Line (MRT - Delayed)",
                "estimated_mins": 24,
                "fare_sgd": 1.49,
                "boarding": "Platform B / C (Eastbound towards Pasir Ris)",
                "notes": "Includes ~15-minute incident delay; expect heavy crowd loads.",
            },
            {
                "mode": "Rail-Only Bypass (NSL -> CCL via Bishan)",
                "estimated_mins": 42,
                "fare_sgd": 1.69,
                "boarding": "Platform A/D (NSL towards Marina South Pier) -> Bishan -> CCL to Buona Vista",
                "notes": "Avoids the EWL disruption corridor completely.",
            },
        ],
    }


def calculate_commute_delay_and_fare(distance_km: float, bus_delay_mins: int) -> dict:
    """Calculates estimated delay impact and fare refund eligibility for a disrupted commute."""
    safe_distance = max(0.0, float(distance_km))
    safe_delay = max(0, int(bus_delay_mins))

    # Standard Singapore MRT/bus distance-based fare estimate (SGD)
    if safe_distance <= 3.2:
        base_fare_sgd = 1.09
    elif safe_distance <= 4.2:
        base_fare_sgd = 1.19
    elif safe_distance <= 5.2:
        base_fare_sgd = 1.29
    elif safe_distance <= 6.2:
        base_fare_sgd = 1.39
    else:
        extra_km = safe_distance - 6.2
        base_fare_sgd = round(min(2.47, 1.39 + (extra_km * 0.09)), 2)

    # Refund eligibility: delays of 15+ minutes qualify for full fare refund estimate;
    # delays between 5 and 14 minutes qualify for a partial 50% courtesy/refund estimate.
    if safe_delay >= 15:
        refund_tier = "full_refund"
        refund_rate = 1.0
    elif safe_delay >= 5:
        refund_tier = "partial_refund"
        refund_rate = 0.5
    else:
        refund_tier = "no_refund"
        refund_rate = 0.0

    estimated_refund_sgd = round(base_fare_sgd * refund_rate, 2)
    net_fare_after_refund_sgd = round(max(0.0, base_fare_sgd - estimated_refund_sgd), 2)

    return {
        "distance_km": safe_distance,
        "bus_delay_mins": safe_delay,
        "estimated_base_fare_sgd": base_fare_sgd,
        "refund_tier": refund_tier,
        "estimated_refund_sgd": estimated_refund_sgd,
        "net_fare_after_refund_sgd": net_fare_after_refund_sgd,
        "notes": (
            "Estimated fare and refund calculation for disruption tracking; "
            "free bridging/waived buses already charge $0.00 at boarding."
        ),
    }
