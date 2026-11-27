#pragma once

#include <string>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>
#include <sstream>

struct CompleteLoopFactSheet {
  unsigned NestDepth;
  bool IsStraightLineBody;
  int64_t TripCount;
  unsigned TripMultiple;
  unsigned HardwareLatencyCost;
  unsigned VectorWidthBits;
  bool IsVectorized;
  unsigned MemoryLoads;
  unsigned MemoryStores;
  bool HasNeighborOffsets;
};

struct MicroIRLoopDirectorDecision {
  unsigned UnrollFactor;
  double Confidence;
  bool ShouldApply;
};

class MicroIRLoopDirectorClient {
  std::string SocketPath;

public:
  explicit MicroIRLoopDirectorClient(std::string Path = "/tmp/laya_oracle.sock") 
      : SocketPath(std::move(Path)) {}

  MicroIRLoopDirectorDecision query(const CompleteLoopFactSheet &F, double Threshold = 0.50) {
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
            << "\"depth\": " << F.NestDepth << ", "
            << "\"straight_line\": " << (F.IsStraightLineBody ? "true" : "false") << ", "
            << "\"trip_count\": " << F.TripCount << ", "
            << "\"trip_multiple\": " << F.TripMultiple << ", "
            << "\"hardware_cost\": " << F.HardwareLatencyCost << ", "
            << "\"is_vectorized\": " << (F.IsVectorized ? "true" : "false") << ", "
            << "\"vector_bits\": " << F.VectorWidthBits << ", "
            << "\"loads\": " << F.MemoryLoads << ", "
            << "\"stores\": " << F.MemoryStores << ", "
            << "\"neighbor_offsets\": " << (F.HasNeighborOffsets ? "true" : "false")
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
