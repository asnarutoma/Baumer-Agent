# Baumer Product Selector Agent

An AI agent that recommends Baumer products based on application descriptions, using the official Baumer website as the source of truth.

## Features

- Describe an industrial application in natural language
- Get product recommendations from Baumer's portfolio
- Every recommendation cites the official Baumer product page or datasheet
- Covers core product families: level, pressure, temperature, flow, force, and encoders

## Setup

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager
- A Mistral API key from [Mistral Studio](https://console.mistral.ai/api-keys)

### Installation

1. Install dependencies:

   ```bash
   uv sync
   ```

2. Set your Mistral API key:

   ```bash
   export MISTRAL_API_KEY="your-api-key-here"
   ```

   Or create a `.env` file:

   ```
   MISTRAL_API_KEY=your-api-key-here
   ```

### Running the agent

Describe your application as a command argument:

```bash
uv run python main.py "I need to measure pressure in a hygienic food processing tank"
```

Or run interactively:

```bash
uv run python main.py
```

The agent will search Baumer's website and recommend suitable products with source citations.

## Example queries

- "Point level detection in a chemical storage tank"
- "Temperature monitoring for a data centre cooling circuit"
- "Hygienic pressure measurement for pharmaceutical production"
- "Flow switch for cooling water monitoring"
- "Strain gauge for force measurement in a welding application"

## Product families covered

- **Level**: CleverLevel LBFS, LBFI, capacitive level sensors
- **Pressure**: PBMN, PBMH, PDR, PP56, mechanical gauges
- **Temperature**: PT20, FlexTop, head-mounted transmitters
- **Flow**: Calorimetric flow switches, flow monitors
- **Force**: DLM20 strain sensors, PA418 displays
- **Encoders**: Incremental, absolute, programmable

## Accuracy

The agent only recommends products it can verify on Baumer's official website. Every recommendation includes a link to the source product page or configurator. If no suitable product is found, the agent says so honestly.

## How it works

The agent uses Mistral's Agents SDK with web search capabilities. When you describe an application:

1. The agent analyses your requirements
2. It searches Baumer's website for relevant product families
3. It opens product pages to verify specifications
4. It recommends products with source citations

## Deployment

To deploy this agent to Mistral Studio (managed or self-hosted), see the [Agents SDK deployment documentation](https://docs.mistral.ai/studio/agents/getting-started/deploy-it).
