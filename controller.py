"""Stateful glue between the UI and the Equalizer APO config file."""
import boost_logic as bl
import apo_config as ac


class BoostController:
    """Holds the current percent and applies it to Equalizer APO.

    ``enabled`` False forces 0 dB (100%) without forgetting the chosen percent,
    so toggling back on restores the previous boost.
    """

    def __init__(self, config_path=None):
        self.config_path = config_path or ac.default_config_path()
        self.enabled = True
        current_db = ac.read_gain_db(self.config_path)
        self.percent = bl.clamp_percent(round(bl.db_to_percent(current_db)))
        self.enabled = current_db > 0.0001 or self.percent > bl.MIN_PERCENT

    def apo_ready(self):
        return ac.is_apo_installed(self.config_path)

    def effective_db(self):
        if not self.enabled:
            return 0.0
        return bl.percent_to_db(self.percent)

    def apply(self):
        """Write the effective gain. Raises PermissionError if not elevated."""
        ac.write_gain_db(self.config_path, self.effective_db())

    def set_percent(self, percent):
        self.percent = bl.clamp_percent(int(round(percent)))
        self.enabled = self.percent > bl.MIN_PERCENT
        self.apply()
        return self.percent

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)
        self.apply()

    def reset(self):
        self.percent = bl.MIN_PERCENT
        self.enabled = False
        self.apply()
