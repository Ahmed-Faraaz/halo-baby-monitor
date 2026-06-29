# HALO Documentation

This folder contains the main engineering documentation, diagrams, screenshots, and presentation materials for the HALO infant wellness monitoring system.

HALO was developed as a capstone prototype combining a wearable sensing node, dock/base station, analytics backend, cry classification pipeline, and caregiver-facing dashboard.

---

## Documentation Index

| File | Description |
|---|---|
| [final_presentation.pdf](./final_presentation.pdf) | Final presentation summarizing the project motivation, market gap, system architecture, wearable design, dock, dashboard, and prototype results. |
| [system_design.md](./system_design.md) | Technical system design document covering architecture, subsystem decomposition, hardware design, software module design, interfaces, traceability, and operational behaviour. |
| [system_requirements_hazard_analysis.md](./system_requirements_hazard_analysis.md) | Requirements and hazard analysis document covering system scope, monitored/controlled variables, assumptions, safety hazards, and derived requirements. |

---

## Recommended Reading Order

For a quick project overview:

1. [final_presentation.pdf](./final_presentation.pdf)
2. [system_design.md](./system_design.md)
3. [system_requirements_hazard_analysis.md](./system_requirements_hazard_analysis.md)

For a technical review:

1. [system_requirements_hazard_analysis.md](./system_requirements_hazard_analysis.md)
2. [system_design.md](./system_design.md)
3. [final_presentation.pdf](./final_presentation.pdf)

---

## Visual Assets

The following images are used to support the main project README and documentation.

| File | Description |
|---|---|
| [dashboard_sample.png](./dashboard_sample.png) | Sample caregiver dashboard showing current prediction, vitals, battery, and recent cry history. |
| [full_system_pipeline_diagram.png](./full_system_pipeline_diagram.png) | End-to-end system pipeline showing wearable, dock, backend, and web app communication. |
| [wearable_diagram_1.png](./wearable_diagram_1.png) | Wearable design diagram showing internal component layout and microphone placement. |
| [wearable_diagram_2.png](./wearable_diagram_2.png) | Wearable design diagram showing sensor placement and charging interface. |
| [wearable_schematic.png](./wearable_schematic.png) | Hardware schematic for the wearable sensing node. |

---

## Generated Media Folders

The following folders contain images extracted from the converted Markdown documents.

| Folder | Description |
|---|---|
| [system_design_media/](./system_design_media/) | Images and figures extracted from the system design document. |
| [system_requirements_hazard_analysis_media/](./system_requirements_hazard_analysis_media/) | Images and figures extracted from the system requirements and hazard analysis document. |

Do not delete these media folders unless the corresponding image links inside the Markdown documents are updated or removed.

---

## Document Summaries

### System Requirements and Hazard Analysis

The requirements and hazard analysis document defines what HALO must do and what safety constraints it must satisfy.

It includes:

- Purpose and scope
- Desired system behaviour
- Stakeholder analysis
- Glossary and system variables
- Monitored variables such as acoustic signal, skin temperature, heart rate, battery level, communication link, and device attachment
- Controlled variables such as cry detection, cry category, caregiver alert, device status, and safe ambient volume
- Assumptions and operating conditions
- Context and functional decomposition diagrams
- Fault tree analysis
- Mechanical, hardware, sensor, and software requirements
- Undesired event handling

### System Design

The system design document explains how HALO is implemented from a technical perspective.

It includes:

- System overview and subsystem decomposition
- Wearable sensing node architecture
- Dock/base station architecture
- Backend and web interface responsibilities
- Monitored-to-input and output-to-controlled variable mappings
- Hardware component selection and rationale
- Software module decomposition using the Parnas information-hiding approach
- Module interface specifications
- Traceability to functional and safety requirements
- Startup sequence and undesired event handling

### Final Presentation

The final presentation provides a concise visual summary of the project.

It includes:

- Project motivation
- Market gap
- Design requirements
- Hazard analysis summary
- HALO system overview
- Wearable design
- Dock design
- System workflow
- Dashboard preview
- Prototype implementation

---

