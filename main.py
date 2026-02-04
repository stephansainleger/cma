#!/usr/bin/env python3
"""
CMA Simulator - Mutual Credit Association Simulator
Application entry point
"""

from cma.ui.app import CMASimulatorApp


def main():
    app = CMASimulatorApp()
    app.run()


if __name__ == "__main__":
    main()
