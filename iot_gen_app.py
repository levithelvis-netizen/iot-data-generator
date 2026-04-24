import wx
import json
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from faker import Faker


class IoTFrame(wx.Frame):
    def __init__(self):
        super().__init__(parent=None, title="IoT Fake Data Generator", size=(700, 400))
        self.fake = Faker()
        self.users_df = None
        self.sensors_df = None
        self.build_gui()
        self.Centre()
        self.Show()

    def build_gui(self):
        panel = wx.Panel(self)

        menu_bar = wx.MenuBar()

        file_menu = wx.Menu()
        generate_item = file_menu.Append(wx.ID_ANY, "Generate IoT", "Generate fake IoT data")
        save_json_item = file_menu.Append(wx.ID_ANY, "Save JSON", "Save generated data as JSON")
        save_csv_item = file_menu.Append(wx.ID_ANY, "Save CSV", "Save generated data as CSV")
        file_menu.AppendSeparator()
        exit_item = file_menu.Append(wx.ID_EXIT, "Exit", "Exit application")

        stats_menu = wx.Menu()
        descriptive_item = stats_menu.Append(wx.ID_ANY, "Descriptive", "Show descriptive statistics")
        plot_a_item = stats_menu.Append(wx.ID_ANY, "Plot A", "Histogram of outside temperature")
        plot_b_item = stats_menu.Append(wx.ID_ANY, "Plot B", "Line graph of outside vs room temperature")
        plot_c_item = stats_menu.Append(wx.ID_ANY, "Plot C", "Histogram of room/outside temp and humidity")

        menu_bar.Append(file_menu, "File")
        menu_bar.Append(stats_menu, "Statistics")
        self.SetMenuBar(menu_bar)

        self.Bind(wx.EVT_MENU, self.on_generate_iot, generate_item)
        self.Bind(wx.EVT_MENU, self.on_save_json, save_json_item)
        self.Bind(wx.EVT_MENU, self.on_save_csv, save_csv_item)
        self.Bind(wx.EVT_MENU, self.on_exit, exit_item)
        self.Bind(wx.EVT_MENU, self.on_descriptive, descriptive_item)
        self.Bind(wx.EVT_MENU, self.on_plot_a, plot_a_item)
        self.Bind(wx.EVT_MENU, self.on_plot_b, plot_b_item)
        self.Bind(wx.EVT_MENU, self.on_plot_c, plot_c_item)

        title = wx.StaticText(panel, label="IoT Fake Data Generator")
        title_font = title.GetFont()
        title_font.PointSize += 6
        title_font = title_font.Bold()
        title.SetFont(title_font)

        instructions = wx.StaticText(
            panel,
            label=(
                "Use File -> Generate IoT to create 1000 users and 1000 sensor records per user.\n"
                "Then use File -> Save JSON or Save CSV to save the generated data.\n"
                "Use the Statistics menu to view descriptive stats and plots."
            )
        )

        self.summary_text = wx.StaticText(panel, label="No data generated yet.")

        layout = wx.BoxSizer(wx.VERTICAL)
        layout.Add(title, 0, wx.ALL | wx.CENTER, 15)
        layout.Add(instructions, 0, wx.ALL | wx.CENTER, 10)
        layout.Add(self.summary_text, 0, wx.ALL | wx.CENTER, 20)
        panel.SetSizer(layout)

        self.statusbar = self.CreateStatusBar()
        self.statusbar.SetStatusText("Ready")

    def on_exit(self, event):
        self.Close()

    def check_data(self):
        if self.users_df is None or self.sensors_df is None:
            wx.MessageBox("Please generate IoT data first.", "No Data", wx.OK | wx.ICON_WARNING)
            return False
        return True

    def build_timestamp_pool(self):
        start = datetime(2015, 1, 1, 0, 0, 0)
        now = datetime.now().replace(minute=0, second=0, microsecond=0)
        timestamps = []
        current = start
        while current <= now:
            timestamps.append(current)
            current += timedelta(hours=6)
        return timestamps

    def make_users(self, num_users):
        users = []
        for i in range(1, num_users + 1):
            first_name = self.fake.first_name()
            last_name = self.fake.last_name()
            age = random.randint(18, 90)
            gender = random.choice(["Male", "Female", "Non-Binary"])
            username = f"{first_name.lower()}.{last_name.lower()}{i}"
            address = self.fake.address().replace("\n", ", ")
            email = f"{username}@example.com"

            users.append({
                "user_id": i,
                "firstname": first_name,
                "lastname": last_name,
                "age": age,
                "gender": gender,
                "username": username,
                "address": address,
                "email": email
            })

        return pd.DataFrame(users)

    def make_sensor_data(self, users_df, sensor_records_per_user):
        timestamps = self.build_timestamp_pool()
        sensor_frames = []

        progress = wx.ProgressDialog(
            "Generating IoT Data",
            "Creating user sensor records...",
            maximum=len(users_df),
            parent=self,
            style=wx.PD_APP_MODAL | wx.PD_AUTO_HIDE | wx.PD_ELAPSED_TIME | wx.PD_REMAINING_TIME
        )

        for idx, user in users_df.iterrows():
            chosen = sorted(random.sample(timestamps, sensor_records_per_user))

            outside_temp = np.round(np.random.uniform(70, 95, sensor_records_per_user), 2)
            room_temp = np.round(outside_temp - np.random.uniform(0, 10, sensor_records_per_user), 2)

            outside_humidity = np.round(np.random.uniform(50, 95, sensor_records_per_user), 2)
            room_humidity = np.round(outside_humidity - np.random.uniform(0, 10, sensor_records_per_user), 2)

            frame = pd.DataFrame({
                "user_id": user["user_id"],
                "date": [dt.strftime("%Y-%m-%d") for dt in chosen],
                "time": [dt.strftime("%H:%M:%S") for dt in chosen],
                "outside_temperature": outside_temp,
                "outside_humidity": outside_humidity,
                "room_temperature": room_temp,
                "room_humidity": room_humidity
            })

            sensor_frames.append(frame)
            progress.Update(idx + 1)

        progress.Destroy()
        return pd.concat(sensor_frames, ignore_index=True)

    def on_generate_iot(self, event):
        try:
            self.statusbar.SetStatusText("Generating data...")
            wx.BeginBusyCursor()

            num_users = 1000
            sensor_records_per_user = 1000

            self.users_df = self.make_users(num_users)
            self.sensors_df = self.make_sensor_data(self.users_df, sensor_records_per_user)

            self.summary_text.SetLabel(
                f"Generated {len(self.users_df):,} user records and {len(self.sensors_df):,} sensor records."
            )
            self.statusbar.SetStatusText("Generation complete")
            wx.MessageBox(
                f"Successfully generated {len(self.users_df):,} users and {len(self.sensors_df):,} sensor records.",
                "Success",
                wx.OK | wx.ICON_INFORMATION
            )

        except Exception as e:
            self.statusbar.SetStatusText("Generation failed")
            wx.MessageBox(f"Error generating data:\n{e}", "Error", wx.OK | wx.ICON_ERROR)

        finally:
            if wx.IsBusy():
                wx.EndBusyCursor()

    def on_save_json(self, event):
        if not self.check_data():
            return

        with wx.FileDialog(
            self,
            "Save JSON file",
            wildcard="JSON files (*.json)|*.json",
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT
        ) as file_dialog:

            if file_dialog.ShowModal() == wx.ID_CANCEL:
                return

            path = file_dialog.GetPath()

            try:
                self.statusbar.SetStatusText("Saving JSON...")
                wx.BeginBusyCursor()

                payload = {
                    "users": self.users_df.to_dict(orient="records"),
                    "sensor_records": self.sensors_df.to_dict(orient="records")
                }

                with open(path, "w", encoding="utf-8") as f:
                    json.dump(payload, f, indent=4)

                self.statusbar.SetStatusText("JSON saved")
                wx.MessageBox("JSON file saved successfully.", "Saved", wx.OK | wx.ICON_INFORMATION)

            except Exception as e:
                self.statusbar.SetStatusText("Save failed")
                wx.MessageBox(f"Error saving JSON:\n{e}", "Error", wx.OK | wx.ICON_ERROR)

            finally:
                if wx.IsBusy():
                    wx.EndBusyCursor()

    def on_save_csv(self, event):
        if not self.check_data():
            return

        with wx.FileDialog(
            self,
            "Save CSV file",
            wildcard="CSV files (*.csv)|*.csv",
            style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT
        ) as file_dialog:

            if file_dialog.ShowModal() == wx.ID_CANCEL:
                return

            path = file_dialog.GetPath()

            try:
                self.statusbar.SetStatusText("Saving CSV...")
                wx.BeginBusyCursor()

                merged = self.sensors_df.merge(self.users_df, on="user_id", how="left")
                merged.to_csv(path, index=False)

                self.statusbar.SetStatusText("CSV saved")
                wx.MessageBox("CSV file saved successfully.", "Saved", wx.OK | wx.ICON_INFORMATION)

            except Exception as e:
                self.statusbar.SetStatusText("Save failed")
                wx.MessageBox(f"Error saving CSV:\n{e}", "Error", wx.OK | wx.ICON_ERROR)

            finally:
                if wx.IsBusy():
                    wx.EndBusyCursor()

    def on_descriptive(self, event):
        if not self.check_data():
            return

        stats = self.sensors_df[
            ["outside_temperature", "outside_humidity", "room_temperature", "room_humidity"]
        ].describe().round(2).to_string()

        dialog = wx.MessageDialog(
            self,
            stats,
            "Descriptive Statistics",
            wx.OK | wx.ICON_INFORMATION
        )
        dialog.ShowModal()
        dialog.Destroy()

    def on_plot_a(self, event):
        if not self.check_data():
            return

        plt.figure()
        self.sensors_df["outside_temperature"].plot(kind="hist", bins=25)
        plt.title("Plot A - Histogram of Outside Temperature")
        plt.xlabel("Outside Temperature")
        plt.ylabel("Frequency")
        plt.tight_layout()
        plt.show()

    def on_plot_b(self, event):
        if not self.check_data():
            return

        sample_df = self.sensors_df.sample(1000, random_state=42).reset_index(drop=True)

        plt.figure()
        plt.plot(sample_df["outside_temperature"], label="Outside Temperature")
        plt.plot(sample_df["room_temperature"], label="Room Temperature")
        plt.title("Plot B - Outside vs Room Temperature")
        plt.xlabel("Sample Index")
        plt.ylabel("Temperature")
        plt.legend()
        plt.tight_layout()
        plt.show()

    def on_plot_c(self, event):
        if not self.check_data():
            return

        sample_df = self.sensors_df.sample(1000, random_state=42)

        plt.figure()
        plt.hist(sample_df["outside_temperature"], bins=20, alpha=0.5, label="Outside Temperature")
        plt.hist(sample_df["room_temperature"], bins=20, alpha=0.5, label="Room Temperature")
        plt.hist(sample_df["outside_humidity"], bins=20, alpha=0.5, label="Outside Humidity")
        plt.hist(sample_df["room_humidity"], bins=20, alpha=0.5, label="Room Humidity")
        plt.title("Plot C - Histogram of Temperature and Humidity")
        plt.xlabel("Value")
        plt.ylabel("Frequency")
        plt.legend()
        plt.tight_layout()
        plt.show()


def main():
    app = wx.App()
    IoTFrame()
    app.MainLoop()


if __name__ == "__main__":
    main()