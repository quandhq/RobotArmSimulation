#include <iostream>
#include <Eigen/Dense>

int main() {
    // 1. The Shoulder (Spherical Joint at origin: 0, 0, 0)
    // Because position q = (0,0,0), linear velocity v is strictly 0.
    Eigen::Matrix<double, 6, 1> S1; // Yaw (spins around Z-axis)
    S1 << 0, 0, 1, 0, 0, 0;
    
    Eigen::Matrix<double, 6, 1> S2; // Pitch (spins around Y-axis)
    S2 << 0, 1, 0, 0, 0, 0;

    Eigen::Matrix<double, 6, 1> S3; // Roll (spins around X-axis)
    S3 << 1, 0, 0, 0, 0, 0;

    // 2. The Elbow (Hinge Joint at L1: 0.4, 0, 0)
    // w = (0, 1, 0)
    // v = -w x q = (0, 0, 0.4)
    Eigen::Matrix<double, 6, 1> S4; // Pitch (spins around Y-axis)
    S4 << 0, 1, 0, 0, 0, 0.4;

    std::cout << "--- Humanoid Arm Base Screw Axes ---\n";
    std::cout << "S1 (Shoulder Yaw Z):\n" << S1.transpose() << "\n\n";
    std::cout << "S2 (Shoulder Pitch Y):\n" << S2.transpose() << "\n\n";
    std::cout << "S3 (Shoulder Roll X):\n" << S3.transpose() << "\n\n";
    std::cout << "S4 (Elbow Pitch Y):\n" << S4.transpose() << "\n\n";

    return 0;
}