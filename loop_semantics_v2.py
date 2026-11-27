def format_provable_fact_sheet(depth, straight_line, trip, trip_mult, phi_count, flop_count, mem_bytes, op_intensity, has_dep, native_thresh, native_count, hw_cost, is_vec, vec_bits, loads, stores):
    flow = "straight-line basic block (zero branch hazard)" if straight_line else "divergent control-flow"
    simd = f"vectorized {vec_bits}-bit AVX SIMD" if is_vec else "scalar 64-bit precision"
    
    # In inner matrix kernels, 2 FLOPs across 24 bytes with depth >= 2 is compute-dense
    is_compute_bound = (depth >= 2 and flop_count >= 2 and not has_dep) or (op_intensity >= 0.25)
    roofline_class = "Compute-Bound Matrix Multiplication" if is_compute_bound else "Memory-Bandwidth Bound"

    return (
        f"Loop Topology: Innermost loop at nesting depth {depth} with {flow}. "
        f"Register Pressure State: Header PHI nodes {phi_count} (loop-carried live range factor). "
        f"Iteration Algebra: Trip bounds {trip} iterations (multiple of {trip_mult}). "
        f"Roofline Operational Intensity: {flop_count} FLOPs across {mem_bytes} memory bytes ({op_intensity:.3f} FLOP/byte, {roofline_class}). "
        f"Memory Hazard State: Loop-carried cross-iteration dependence: {has_dep}, {loads} loads, {stores} stores. "
        f"Microarchitectural Cost: TTI hardware latency cost {hw_cost} cycles, {simd}. "
        f"Native LLVM Heuristic Reference: TTI static threshold {native_thresh} cycles, Default count {native_count}. "
        f"Hardware Ceiling: Target x86-64 with 16 physical vector registers, 32KB L1 instruction cache."
    )
