def format_fact_sheet(depth, straight_line, trip_count, trip_multiple, hw_cost, is_vec, vec_bits, loads, stores, neighbor_offsets):
    """
    Continuous, Non-Templated Microarchitectural Representation.
    Generates a unique description for every loop from physical compiler metrics.
    """
    body_flow = "straight-line single basic block" if straight_line else "divergent control-flow with internal branches"
    simd_desc = f"vectorized {vec_bits}-bit AVX SIMD" if is_vec else "scalar 64-bit precision"
    trip_desc = f"{trip_count} iterations (multiple of {trip_multiple})" if trip_count != -1 else f"dynamic runtime bounds (multiple of {trip_multiple})"
    
    return (
        f"Loop Topology: Innermost loop at nesting depth {depth} with {body_flow}. "
        f"Iteration Space: Trip bounds {trip_desc}. "
        f"Microarchitectural Profile: TTI hardware latency cost {hw_cost} cycles, {simd_desc}. "
        f"Dataflow Memory: {loads} memory loads, {stores} stores, spatial neighbor offset dependencies: {neighbor_offsets}. "
        f"Hardware Constraints: Target x86-64 with 16 vector registers, 32KB L1 instruction cache."
    )
