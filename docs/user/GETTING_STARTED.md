# Getting Started with Shift Schedule

This guide will help you install and set up the Shift Schedule custom integration for Home Assistant.

## Prerequisites

- Home Assistant 2026.12.0 or newer

## Installation

### Via the Marketplace (recommended)

1. Go to **Settings** → **Marketplace**
2. Add this repository as a custom repository: `https://github.com/Waschdel/shift-schedule`, category "Integration". The Marketplace asks you to connect a GitHub account for repositories outside its catalog.
3. Open "Shift Schedule" and click "Download"

A restart is not needed for the first installation; updates and removal ask for one.

An installation made through HACS earlier carries over to the Marketplace on its own.

### Manual Installation

1. Download `shift_schedule.zip` from the [latest release](https://github.com/Waschdel/shift-schedule/releases)
2. Unpack it into a new folder `custom_components/shift_schedule/` in your Home Assistant configuration directory; its files are at the root of the archive
3. Restart Home Assistant

## Initial Setup

After installation, add the integration:

1. Go to **Settings** → **Devices & Services**
2. Click **+ Add Integration**
3. Search for "Shift Schedule"
4. Enter a name, for example the name of the person, and select **Submit**

Repeat this for every person who has a schedule.

## Enter your first shifts

1. Go to **Settings** → **Tools** → **Actions** and choose **Shift Schedule: Set shifts**
2. Pick your schedule and the first day
3. Enter one entry per day, for example `06:00-14:00, 06:00-14:00, 22:00-06:00, -`
4. Select **Perform action**

The shifts are now in the calendar, where you can change them one by one. All ways to enter shifts are in
[CONFIGURATION.md](./CONFIGURATION.md).

## Troubleshooting

### Debug Logging

Enable debug logging to troubleshoot issues:

```yaml
logger:
  default: warning
  logs:
    custom_components.shift_schedule: debug
```

Add this to `configuration.yaml`, restart, and reproduce the issue. Check logs for detailed information.

## Next Steps

- See [CONFIGURATION.md](./CONFIGURATION.md) for detailed configuration options
- See [EXAMPLES.md](./EXAMPLES.md) for more automation examples
- Report issues at [GitHub Issues](https://github.com/Waschdel/shift-schedule/issues)

## Support

For help and discussion:

- [GitHub Discussions](https://github.com/Waschdel/shift-schedule/discussions)
- [Home Assistant Community Forum](https://community.home-assistant.io/)
