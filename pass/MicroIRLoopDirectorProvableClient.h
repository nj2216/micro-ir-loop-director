#pragma once

#include <string>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>
#include <sstream>

struct ProvableLoopFactSheet {
  unsigned NestDepth;
  bool IsStraightLineBody;
  int64_t TripCount;
  unsigned TripMultiple;
  
  // Pillar 1: Loop-Carried SSA Variable Pressure (PHI nodes)
  unsigned HeaderPhiCount;
  
  // Pillar 2: Roofline Operational Intensity
  unsigned FlopCount;
  unsigned MemoryBytes;
  float OperationalIntensity;
  
  // Pillar 3: Memory Dependence Hazard
  bool HasLoopCarriedDependency;
  
  // Pillar 4: Native LLVM TTI Preferences
  unsigned NativeUnrollThreshold;
  unsigned NativeDefaultCount;
  
  unsigned HardwareLatencyCost;
  unsigned VectorWidthBits;
  bool IsVectorized;
  unsigned MemoryLoads;
  unsigned MemoryStores;
};

struct MicroIRLoopDirectorDecision {
  unsigned UnrollFactor;
  double Confidence;
  bool ShouldApply;
};

class MicroIRLoopDirectorProvableClient {
  std::string SocketPath;

public:
  explicit MicroIRLoopDirectorProvableClient(std::string Path = "/tmp/laya_provable.sock") 
      : SocketPath(std::move(Path)) {}

  MicroIRLoopDirectorDecision query(const ProvableLoopFactSheet &F, double Threshold = 0.50) {
    int Sock = socket(AF_UNIX, SOCK_STREAM, 0);
    if (Sock < 0) return {1, 0.0, false};

    sockaddr_un Addr{};
    Addr.sun_family = AF_UNIX;
    std::strncpy(Addr.sun_path, SocketPath.c_str(), sizeof(Addr.sun_path) - 1);

    if (connect(Sock, reinterpret_cast<sockaddr*>(&Addr), sizeof(Addr)) < 0) {
      close(Sock);
      return {1, 0.0, false};
    }

    std::ostringstream Payload;
    Payload << "{"
            << "\"nest_depth\": " << F.NestDepth << ", "
            << "\"straight_line\": " << (F.IsStraightLineBody ? "true" : "false") << ", "
            << "\"trip_count\": " << F.TripCount << ", "
            << "\"trip_multiple\": " << F.TripMultiple << ", "
            << "\"phi_count\": " << F.HeaderPhiCount << ", "
            << "\"flop_count\": " << F.FlopCount << ", "
            << "\"memory_bytes\": " << F.MemoryBytes << ", "
            << "\"operational_intensity\": " << F.OperationalIntensity << ", "
            << "\"has_loop_carried_dep\": " << (F.HasLoopCarriedDependency ? "true" : "false") << ", "
            << "\"native_threshold\": " << F.NativeUnrollThreshold << ", "
            << "\"native_default_count\": " << F.NativeDefaultCount << ", "
            << "\"hardware_cost\": " << F.HardwareLatencyCost << ", "
            << "\"is_vectorized\": " << (F.IsVectorized ? "true" : "false") << ", "
            << "\"vector_bits\": " << F.VectorWidthBits << ", "
            << "\"loads\": " << F.MemoryLoads << ", "
            << "\"stores\": " << F.MemoryStores
            << "}\n";

    std::string Req = Payload.str();
    write(Sock, Req.c_str(), Req.size());

    char Buffer[256];
    ssize_t Bytes = read(Sock, Buffer, sizeof(Buffer) - 1);
    close(Sock);

    if (Bytes <= 0) return {1, 0.0, false};
    Buffer[Bytes] = '\0';

    std::istringstream Res(Buffer);
    unsigned Factor = 1;
    double Conf = 0.0;
    if (Res >> Factor >> Conf) {
      bool ValidChoice = (Factor == 1 || Factor == 2 || Factor == 4);
      if (ValidChoice && Conf >= Threshold) {
        return {Factor, Conf, true};
      }
    }

    return {1, Conf, false};
  }
};
