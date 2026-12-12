
import React, { useMemo, useState } from "react";
import {
  BrainCircuit,
  Search,
  Plus,
  Filter,
  RefreshCw,
  MoreHorizontal,
  CheckCircle2,
  AlertCircle,
  XCircle,
  Cpu,
  Database,
  Zap,
  HardDrive,
  Layers,
  Clock3,
  Download,
  ExternalLink,
  X,
  Tag,
  Box,
} from "lucide-react";

import "./ModelRegistry.css";

// Sample model registry data.
// These records will be replaced with real backend API responses.

const initialModels = [
  {
    id: "MODEL-001",
    name: "Llama 3.1 8B",
    provider: "Meta",
    version: "3.1",
    category: "Text Generation",
    parameters: "8B",
    size: "4.9 GB",
    quantization: "Q4_K_M",
    status: "Deployed",
    runtime: "vLLM",
    context: "128K",
    requests: 12480,
    latency: 42,
    description: "General-purpose language model for text generation, reasoning and conversational applications.",
    updated: "12 Dec 2026",
  },
  {
    id: "MODEL-002",
    name: "Mistral 7B",
    provider: "Mistral AI",
    version: "0.3",
    category: "Text Generation",
    parameters: "7B",
    size: "4.2 GB",
    quantization: "Q4_K_M",
    status: "Deployed",
    runtime: "Ollama",
    context: "32K",
    requests: 8960,
    latency: 38,
    description: "Efficient language model designed for fast inference and instruction-following tasks.",
    updated: "11 Dec 2026",
  },
  {
    id: "MODEL-003",
    name: "Qwen 2.5 7B",
    provider: "Alibaba",
    version: "2.5",
    category: "Text Generation",
    parameters: "7B",
    size: "4.4 GB",
    quantization: "Q4_K_M",
    status: "Available",
    runtime: "Transformers",
    context: "128K",
    requests: 0,
    latency: 0,
    description: "Multilingual language model suitable for coding, reasoning and general-purpose tasks.",
    updated: "10 Dec 2026",
  },
  {
    id: "MODEL-004",
    name: "Phi-3 Mini",
    provider: "Microsoft",
    version: "3.8",
    category: "Text Generation",
    parameters: "3.8B",
    size: "2.3 GB",
    quantization: "Q4",
    status: "Deployed",
    runtime: "Ollama",
    context: "128K",
    requests: 5420,
    latency: 29,
    description: "Compact language model optimized for lightweight inference environments.",
    updated: "09 Dec 2026",
  },
  {
    id: "MODEL-005",
    name: "BGE Small",
    provider: "BAAI",
    version: "1.5",
    category: "Embedding",
    parameters: "33M",
    size: "130 MB",
    quantization: "FP16",
    status: "Available",
    runtime: "Transformers",
    context: "512",
    requests: 0,
    latency: 0,
    description: "Embedding model for semantic search, vector retrieval and memory indexing.",
    updated: "08 Dec 2026",
  },
  {
    id: "MODEL-006",
    name: "Llama 3.2 Vision",
    provider: "Meta",
    version: "11B",
    category: "Multimodal",
    parameters: "11B",
    size: "7.8 GB",
    quantization: "Q4",
    status: "Failed",
    runtime: "vLLM",
    context: "128K",
    requests: 0,
    latency: 0,
    description: "Multimodal model supporting visual understanding and text-based interactions.",
    updated: "07 Dec 2026",
  },
];

const statusIcon = {
  Deployed: CheckCircle2,
  Available: Clock3,
  Failed: XCircle,
};

function ModelStatus({ status }) {
  const Icon = statusIcon[status] || AlertCircle;

  return (
    <span className={`model-status ${status.toLowerCase()}`}>
      <Icon size={13} />
      {status}
    </span>
  );
}

function ModelRegistry() {
  const [models, setModels] = useState(initialModels);
  const [search, setSearch] = useState("");
  const [activeFilter, setActiveFilter] = useState("All");
  const [selectedModel, setSelectedModel] = useState(null);
  const [showRegister, setShowRegister] = useState(false);
  const [lastRefresh, setLastRefresh] = useState("Not checked yet");

  const [newModel, setNewModel] = useState({
    name: "",
    provider: "",
    parameters: "",
    size: "",
    category: "Text Generation",
    runtime: "Ollama",
    description: "",
  });

  const deployedCount = models.filter(
    (model) => model.status === "Deployed"
  ).length;

  const availableCount = models.filter(
    (model) => model.status === "Available"
  ).length;

  const failedCount = models.filter(
    (model) => model.status === "Failed"
  ).length;

  const totalRequests = models.reduce(
    (sum, model) => sum + model.requests,
    0
  );

  const filteredModels = useMemo(() => {
    return models.filter((model) => {
      const matchesSearch = [
        model.name,
        model.provider,
        model.id,
        model.category,
      ].some((value) =>
        value.toLowerCase().includes(search.toLowerCase())
      );

      const matchesFilter =
        activeFilter === "All" ||
        model.status === activeFilter;

      return matchesSearch && matchesFilter;
    });
  }, [models, search, activeFilter]);

  const handleRegister = (event) => {
    event.preventDefault();

    if (!newModel.name.trim() || !newModel.provider.trim()) {
      return;
    }

    const model = {
      id: `MODEL-${String(models.length + 1).padStart(3, "0")}`,
      name: newModel.name.trim(),
      provider: newModel.provider.trim(),
      version: "1.0",
      category: newModel.category,
      parameters: newModel.parameters || "Not specified",
      size: newModel.size || "Not specified",
      quantization: "Not specified",
      status: "Available",
      runtime: newModel.runtime,
      context: "Not specified",
      requests: 0,
      latency: 0,
      description: newModel.description || "No description provided.",
      updated: new Date().toLocaleDateString("en-IN"),
    };

    setModels((previous) => [model, ...previous]);

    setNewModel({
      name: "",
      provider: "",
      parameters: "",
      size: "",
      category: "Text Generation",
      runtime: "Ollama",
      description: "",
    });

    setShowRegister(false);
  };

  const handleDeploy = (model) => {
    setModels((previous) =>
      previous.map((item) =>
        item.id === model.id
          ? { ...item, status: "Deployed" }
          : item
      )
    );

    setSelectedModel((previous) =>
      previous?.id === model.id
        ? { ...previous, status: "Deployed" }
        : previous
    );
  };

  const handleRefresh = () => {
    setLastRefresh(new Date().toLocaleTimeString());
  };

  return (
    <div className="model-registry-page">

      {/* HEADER */}
      <div className="registry-header">
        <div>
          <div className="registry-breadcrumb">
            Infrastructure <span>/</span> Model Registry
          </div>

          <h1>Model Registry</h1>

          <p>
            Discover, register and manage language models
            across your distributed inference infrastructure.
          </p>
        </div>

        <div className="registry-header-actions">
          <span className="registry-preview-label">
            Preview Data
          </span>

          <button
            type="button"
            className="registry-refresh-button"
            onClick={handleRefresh}
          >
            <RefreshCw size={15} />
            Refresh
          </button>

          <button
            type="button"
            className="registry-add-button"
            onClick={() => setShowRegister(true)}
          >
            <Plus size={17} />
            Register Model
          </button>
        </div>
      </div>

      {/* NOTICE */}
      <div className="registry-notice">
        <BrainCircuit size={19} />

        <div>
          <strong>Centralized model management</strong>
          <p>
            Manage model metadata and deployment states.
            Current registry records are demonstration data.
          </p>
        </div>
      </div>

      {/* STATS */}
      <div className="registry-stats-grid">

        <div className="registry-stat-card">
          <div className="registry-stat-icon blue">
            <Layers size={21} />
          </div>

          <div>
            <span>Total Models</span>
            <h2>{models.length}</h2>
            <small>Registered models</small>
          </div>
        </div>

        <div className="registry-stat-card">
          <div className="registry-stat-icon green">
            <CheckCircle2 size={21} />
          </div>

          <div>
            <span>Deployed Models</span>
            <h2>{deployedCount}</h2>
            <small>Deployment records</small>
          </div>
        </div>

        <div className="registry-stat-card">
          <div className="registry-stat-icon cyan">
            <Database size={21} />
          </div>

          <div>
            <span>Available Models</span>
            <h2>{availableCount}</h2>
            <small>Ready for deployment</small>
          </div>
        </div>

        <div className="registry-stat-card">
          <div className="registry-stat-icon purple">
            <Zap size={21} />
          </div>

          <div>
            <span>Total Requests</span>
            <h2>{totalRequests.toLocaleString("en-IN")}</h2>
            <small>Sample inference requests</small>
          </div>
        </div>
      </div>

      {/* CATEGORY SUMMARY */}
      <div className="registry-category-grid">

        <div className="registry-category-card">
          <div className="registry-category-icon">
            <BrainCircuit size={19} />
          </div>
          <div>
            <span>Text Generation</span>
            <strong>
              {models.filter((m) => m.category === "Text Generation").length}
            </strong>
          </div>
        </div>

        <div className="registry-category-card">
          <div className="registry-category-icon cyan">
            <Database size={19} />
          </div>
          <div>
            <span>Embedding Models</span>
            <strong>
              {models.filter((m) => m.category === "Embedding").length}
            </strong>
          </div>
        </div>

        <div className="registry-category-card">
          <div className="registry-category-icon purple">
            <Layers size={19} />
          </div>
          <div>
            <span>Multimodal Models</span>
            <strong>
              {models.filter((m) => m.category === "Multimodal").length}
            </strong>
          </div>
        </div>

        <div className="registry-category-card">
          <div className="registry-category-icon orange">
            <AlertCircle size={19} />
          </div>
          <div>
            <span>Failed Models</span>
            <strong>{failedCount}</strong>
          </div>
        </div>
      </div>

      {/* MODEL LIST */}
      <div className="registry-main-panel">

        <div className="registry-panel-header">
          <div>
            <h3>Registered Models</h3>
            <p>
              Browse model configurations and deployment information.
            </p>
          </div>

          <div className="registry-last-refresh">
            <Clock3 size={14} />
            Last UI refresh: {lastRefresh}
          </div>
        </div>

        {/* TOOLBAR */}
        <div className="registry-toolbar">

          <div className="registry-search">
            <Search size={17} />

            <input
              type="text"
              placeholder="Search models, providers or model IDs..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </div>

          <div className="registry-filters">
            <Filter size={15} />

            {["All", "Deployed", "Available", "Failed"].map((filter) => (
              <button
                type="button"
                key={filter}
                className={
                  activeFilter === filter ? "active" : ""
                }
                onClick={() => setActiveFilter(filter)}
              >
                {filter}
              </button>
            ))}
          </div>
        </div>

        {/* TABLE */}
        <div className="registry-table-wrapper">
          <table className="registry-table">
            <thead>
              <tr>
                <th>MODEL</th>
                <th>PROVIDER</th>
                <th>PARAMETERS</th>
                <th>MODEL SIZE</th>
                <th>RUNTIME</th>
                <th>STATUS</th>
                <th>LATENCY</th>
                <th>ACTION</th>
              </tr>
            </thead>

            <tbody>
              {filteredModels.map((model) => (
                <tr key={model.id}>
                  <td>
                    <div className="registry-model-details">
                      <div className="registry-model-avatar">
                        <BrainCircuit size={18} />
                      </div>

                      <div>
                        <strong>{model.name}</strong>
                        <span>{model.id}</span>
                      </div>
                    </div>
                  </td>

                  <td>{model.provider}</td>

                  <td>{model.parameters}</td>

                  <td>{model.size}</td>

                  <td>
                    <span className="registry-runtime">
                      {model.runtime}
                    </span>
                  </td>

                  <td>
                    <ModelStatus status={model.status} />
                  </td>

                  <td>
                    {model.latency ? `${model.latency} ms` : "--"}
                  </td>

                  <td>
                    <button
                      type="button"
                      className="registry-action-button"
                      title="View model details"
                      onClick={() => setSelectedModel(model)}
                    >
                      <MoreHorizontal size={19} />
                    </button>
                  </td>
                </tr>
              ))}

              {filteredModels.length === 0 && (
                <tr>
                  <td colSpan="8" className="registry-empty">
                    No models found. Try another search or filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="registry-table-footer">
          <span>
            Showing {filteredModels.length} of {models.length} models
          </span>

          <span>
            <Database size={14} />
            Model Registry
          </span>
        </div>
      </div>

      {/* MODEL DETAILS MODAL */}
      {selectedModel && (
        <div
          className="registry-modal-overlay"
          onClick={() => setSelectedModel(null)}
        >
          <div
            className="registry-modal"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="registry-modal-header">
              <div>
                <span>MODEL INFORMATION</span>
                <h2>{selectedModel.name}</h2>
              </div>

              <button
                type="button"
                onClick={() => setSelectedModel(null)}
                aria-label="Close model details"
              >
                <X size={19} />
              </button>
            </div>

            <div className="registry-modal-body">

              <div className="registry-modal-status">
                <ModelStatus status={selectedModel.status} />
                <span>{selectedModel.id}</span>
              </div>

              <p className="registry-model-description">
                {selectedModel.description}
              </p>

              <div className="registry-detail-grid">
                <div>
                  <span>Provider</span>
                  <strong>{selectedModel.provider}</strong>
                </div>

                <div>
                  <span>Version</span>
                  <strong>{selectedModel.version}</strong>
                </div>

                <div>
                  <span>Parameters</span>
                  <strong>{selectedModel.parameters}</strong>
                </div>

                <div>
                  <span>Model Size</span>
                  <strong>{selectedModel.size}</strong>
                </div>

                <div>
                  <span>Category</span>
                  <strong>{selectedModel.category}</strong>
                </div>

                <div>
                  <span>Runtime</span>
                  <strong>{selectedModel.runtime}</strong>
                </div>

                <div>
                  <span>Quantization</span>
                  <strong>{selectedModel.quantization}</strong>
                </div>

                <div>
                  <span>Context Window</span>
                  <strong>{selectedModel.context}</strong>
                </div>

                <div>
                  <span>Inference Requests</span>
                  <strong>
                    {selectedModel.requests.toLocaleString("en-IN")}
                  </strong>
                </div>

                <div>
                  <span>Average Latency</span>
                  <strong>
                    {selectedModel.latency
                      ? `${selectedModel.latency} ms`
                      : "--"}
                  </strong>
                </div>

                <div>
                  <span>Last Updated</span>
                  <strong>{selectedModel.updated}</strong>
                </div>
              </div>
            </div>

            <div className="registry-modal-footer">
              {selectedModel.status !== "Deployed" && (
                <button
                  type="button"
                  className="registry-deploy-button"
                  onClick={() => handleDeploy(selectedModel)}
                >
                  <Zap size={15} />
                  Mark as Deployed
                </button>
              )}

              <button
                type="button"
                className="registry-close-button"
                onClick={() => setSelectedModel(null)}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* REGISTER MODEL MODAL */}
      {showRegister && (
        <div
          className="registry-modal-overlay"
          onClick={() => setShowRegister(false)}
        >
          <div
            className="registry-modal register-modal"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="registry-modal-header">
              <div>
                <span>MODEL MANAGEMENT</span>
                <h2>Register New Model</h2>
              </div>

              <button
                type="button"
                onClick={() => setShowRegister(false)}
                aria-label="Close registration"
              >
                <X size={19} />
              </button>
            </div>

            <form onSubmit={handleRegister}>
              <div className="registry-form-body">

                <label>
                  Model Name *
                  <input
                    type="text"
                    placeholder="e.g. Llama 3.1 8B"
                    value={newModel.name}
                    onChange={(event) =>
                      setNewModel({
                        ...newModel,
                        name: event.target.value,
                      })
                    }
                    required
                  />
                </label>

                <label>
                  Provider *
                  <input
                    type="text"
                    placeholder="e.g. Meta"
                    value={newModel.provider}
                    onChange={(event) =>
                      setNewModel({
                        ...newModel,
                        provider: event.target.value,
                      })
                    }
                    required
                  />
                </label>

                <div className="registry-form-row">
                  <label>
                    Parameters
                    <input
                      type="text"
                      placeholder="e.g. 8B"
                      value={newModel.parameters}
                      onChange={(event) =>
                        setNewModel({
                          ...newModel,
                          parameters: event.target.value,
                        })
                      }
                    />
                  </label>

                  <label>
                    Model Size
                    <input
                      type="text"
                      placeholder="e.g. 4.9 GB"
                      value={newModel.size}
                      onChange={(event) =>
                        setNewModel({
                          ...newModel,
                          size: event.target.value,
                        })
                      }
                    />
                  </label>
                </div>

                <div className="registry-form-row">
                  <label>
                    Category
                    <select
                      value={newModel.category}
                      onChange={(event) =>
                        setNewModel({
                          ...newModel,
                          category: event.target.value,
                        })
                      }
                    >
                      <option>Text Generation</option>
                      <option>Embedding</option>
                      <option>Multimodal</option>
                    </select>
                  </label>

                  <label>
                    Runtime
                    <select
                      value={newModel.runtime}
                      onChange={(event) =>
                        setNewModel({
                          ...newModel,
                          runtime: event.target.value,
                        })
                      }
                    >
                      <option>Ollama</option>
                      <option>vLLM</option>
                      <option>Transformers</option>
                    </select>
                  </label>
                </div>

                <label>
                  Description
                  <textarea
                    rows="3"
                    placeholder="Describe the model and its purpose..."
                    value={newModel.description}
                    onChange={(event) =>
                      setNewModel({
                        ...newModel,
                        description: event.target.value,
                      })
                    }
                  />
                </label>

                <div className="registry-form-note">
                  <AlertCircle size={15} />
                  This creates a local preview record only. It does not
                  download or deploy a real model.
                </div>
              </div>

              <div className="registry-modal-footer">
                <button
                  type="button"
                  className="registry-close-button"
                  onClick={() => setShowRegister(false)}
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  className="registry-deploy-button"
                >
                  <Plus size={15} />
                  Register Model
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* FOOTER */}
      <div className="registry-footer">
        <span>
          <Box size={14} />
          Distributed Memory Grid
        </span>

        <span>Model Registry · Sample preview</span>
      </div>
    </div>
  );
}

export default ModelRegistry;
