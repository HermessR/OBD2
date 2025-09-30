def analyze_data(data):
    """
    Analyze OBD2 and GPS data, return issues if found
    """
    issues = []

    # Handle new JSON structure
    obd = data.get("obd_data", data)

    # Example rules
    if obd.get("coolant_temp", 0) > 110:
        issues.append({
            "sensor": "Coolant Temperature",
            "value": obd["coolant_temp"],
            "issue": "Critical: Engine overheating",
            "recommendation": "Stop vehicle immediately and check cooling system."
        })

    if obd.get("rpm", 0) > 5000:
        issues.append({
            "sensor": "RPM",
            "value": obd["rpm"],
            "issue": "Warning: High engine RPM",
            "recommendation": "Reduce throttle to avoid engine wear."
        })

    if obd.get("fuel_level", 100) < 15:
        issues.append({
            "sensor": "Fuel Level",
            "value": obd["fuel_level"],
            "issue": "Warning: Low fuel level",
            "recommendation": "Refuel as soon as possible."
        })

    # Check DTC codes
    for code in obd.get("dtc_codes", []):
        issues.append({
            "code": code,
            "description": "Diagnostic trouble code detected",
            "recommendation": "Check vehicle service manual for details."
        })

    return {"issues": issues}
