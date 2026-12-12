
import React, { useMemo, useState } from "react";
import {
  Server,
  Activity,
  Cpu,
  Database,
  Network,
  Search,
  RefreshCw,
  MoreHorizontal,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  HardDrive,
  Clock3,
  ArrowUpRight,
  Wifi,
  Filter,
  Layers,
} from "lucide-react";

import "./Cluster.css";

// Sample preview data.
// Replace this array with actual backend API data during integration.
const initialNodes = [
  {
    id: "DMG-NODE-001",
    name: "Memory Node 01",
    host: "192.168.1.101",
    region: "Primary Region",
    status: "Healthy",
    cpu: 34,
    memory: 72,
    storage: 45,
    latency: 12,
    requests: 2480,
    uptime: "12d 08h",
    role: "Inference Worker",
  },
  {
    id: "DMG-NODE-002",
    name: "Memory Node 02",
    host: "192.168.1.102",
    region: "Primary Region",
    status: "Healthy",
    cpu: 48,
    memory: 58,
    storage: 62,
    latency: 15,
    requests: 1920,
    uptime: "10d 14h",
    role: "Memory Worker",
  },
  {
    id: "DMG-NODE-003",
    name: "Memory Node 03",
    host: "192.168.1.103",
    region: "Secondary Region",
    status: "Healthy",
    cpu: 62,
    memory: 85,
    storage: 76,
    latency: 18,
    requests: 3150,
    uptime: "8d 06h",
    role: "Inference Worker",
  },
  {
    id: "DMG-NODE-004",
    name: "Memory Node 04",
    host: "192.168.1.104",
    region: "Secondary Region",
    status: "Warning",
    cpu: 78,
    memory: 91,
    storage: 83,
    latency: 31,
    requests: 1240,
    uptime: "6d 11h",
    role: "Memory Worker",
  },
  {
    id: "DMG-NODE-005",
    name: "Memory Node 05",
    host: "192.168.1.105",
    region: "Primary Region",
    status: "Healthy",
    cpu: 29,
    memory: 46,
    storage: 38,
    latency: 10,
    requests: 2860,
    uptime: "15d 03h",
    role: "Inference Worker",
  },
  {
    id: "DMG-NODE-006",
    name: "Memory Node 06",
    host: "192.168.1.106",
    region: "Secondary Region",
    status: "Offline",
    cpu: 0,
    memory: 0,
    storage: 52,
    latency: 0,
    requests: 0,
    uptime: "--",
    role: "Memory Worker",
  },
];

function StatusBadge({ status }) {
  const icons = {
    Healthy: CheckCircle2,
    Warning: AlertTriangle,
    Offline: XCircle,
  };

  const Icon = icons[status] || AlertTriangle;

  return (
    <span className={`cluster-status ${status.toLowerCase()}`}>
      <Icon size={13} />
      {status}
    </span>
  );
}

function UsageBar({ value, type }) {
  let level = "normal";

  if (value >= 85) {
    level = "high";
  } else if (value >= 70) {
    level = "medium";
  }

  return (
    <div className="usage-container">
      <div className="usage-label">
        <span>{type}</span>
        <strong>{value}%</strong>
      </div>

      <div className="usage-track">
        <div
          className={`usage-fill ${level}`}
          style={{ width: `${value}%` }}
        />
      </div>
    </div>
  );
}

function Cluster() {
  const [nodes] = useState(initialNodes);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("All");
  const [selectedNode, setSelectedNode] = useState(null);
  const [lastChecked, setLastChecked] = useState("Not checked yet");

  const healthyCount = nodes.filter(
    (node) => node.status === "Healthy"
  ).length;

  const warningCount = nodes.filter(
    (node) => node.status === "Warning"
  ).length;

  const offlineCount = nodes.filter(
    (node) => node.status === "Offline"
  ).length;

  const filteredNodes = useMemo(() => {
    return nodes.filter((node) => {
      const matchesSearch =
        node.name.toLowerCase().includes(search.toLowerCase()) ||
        node.id.toLowerCase().includes(search.toLowerCase()) ||
        node.host.toLowerCase().includes(search.toLowerCase());

      const matchesFilter =
        filter === "All" || node.status === filter;

      return matchesSearch && matchesFilter;
    });
  }, [nodes, search, filter]);

  const handleRefresh = () => {
    setLastChecked(new Date().toLocaleTimeString());
  };

  return (
    <div className="cluster-page">

      {/* Header */}
      <div className="cluster-header">
        <div>
          <div className="cluster-breadcrumb">
            Infrastructure <span>/</span> Cluster Nodes
          </div>

          <h1>Cluster Nodes</h1>

          <p>
            Monitor, inspect and manage distributed memory
            infrastructure nodes.
          </p>
        </div>

        <div className="cluster-header-actions">
          <span className="cluster-preview-label">
            Preview Data
          </span>

          <button
            className="cluster-refresh-button"
            onClick={handleRefresh}
            type="button"
          >
            <RefreshCw size={16} />
            Refresh
          </button>
        </div>
      </div>

      {/* Notice */}
      <div className="cluster-notice">
        <Activity size={17} />
        <div>
          <strong>Cluster monitoring preview</strong>
          <p>
            These are sample node records. Live connectivity and
            resource metrics will be connected to your backend.
          </p>
        </div>
      </div>

      {/* Overview Cards */}
      <div className="cluster-overview-grid">

        <div className="cluster-overview-card">
          <div className="cluster-card-icon blue">
            <Server size={21} />
          </div>

          <div className="cluster-card-info">
            <span>Total Nodes</span>
            <h2>{nodes.length}</h2>
            <small>Registered nodes in preview</small>
          </div>
        </div>

        <div className="cluster-overview-card">
          <div className="cluster-card-icon green">
            <CheckCircle2 size={21} />
          </div>

          <div className="cluster-card-info">
            <span>Healthy Nodes</span>
            <h2>{healthyCount}</h2>
            <small>Healthy sample records</small>
          </div>
        </div>

        <div className="cluster-overview-card">
          <div className="cluster-card-icon orange">
            <AlertTriangle size={21} />
          </div>

          <div className="cluster-card-info">
            <span>Warning Nodes</span>
            <h2>{warningCount}</h2>
            <small>Require attention</small>
          </div>
        </div>

        <div className="cluster-overview-card">
          <div className="cluster-card-icon red">
            <XCircle size={21} />
          </div>

          <div className="cluster-card-info">
            <span>Offline Nodes</span>
            <h2>{offlineCount}</h2>
            <small>Not available in preview</small>
          </div>
        </div>
      </div>

      {/* Resource Summary */}
      <div className="cluster-resource-grid">

        <div className="cluster-resource-card">
          <div className="cluster-resource-heading">
            <div className="cluster-resource-icon">
              <Cpu size={19} />
            </div>
            <span>Average CPU Usage</span>
          </div>

          <h2>
            {(
              nodes.reduce((sum, node) => sum + node.cpu, 0) /
              nodes.length
            ).toFixed(1)}%
          </h2>

          <div className="cluster-resource-track">
            <div
              className="cluster-resource-fill cpu"
              style={{
                width: `${
                  nodes.reduce((sum, node) => sum + node.cpu, 0) /
                  nodes.length
                }%`,
              }}
            />
          </div>
        </div>

        <div className="cluster-resource-card">
          <div className="cluster-resource-heading">
            <div className="cluster-resource-icon cyan">
              <Database size={19} />
            </div>
            <span>Average Memory Usage</span>
          </div>

          <h2>
            {(
              nodes.reduce((sum, node) => sum + node.memory, 0) /
              nodes.length
            ).toFixed(1)}%
          </h2>

          <div className="cluster-resource-track">
            <div
              className="cluster-resource-fill memory"
              style={{
                width: `${
                  nodes.reduce((sum, node) => sum + node.memory, 0) /
                  nodes.length
                }%`,
              }}
            />
          </div>
        </div>

        <div className="cluster-resource-card">
          <div className="cluster-resource-heading">
            <div className="cluster-resource-icon purple">
              <Network size={19} />
            </div>
            <span>Total Requests</span>
          </div>

          <h2>
            {nodes
              .reduce((sum, node) => sum + node.requests, 0)
              .toLocaleString("en-IN")}
          </h2>

          <small>Sample processed requests</small>
        </div>
      </div>

      {/* Nodes Table */}
      <div className="cluster-main-panel">

        <div className="cluster-panel-header">
          <div>
            <h3>Registered Nodes</h3>
            <p>
              Detailed overview of distributed cluster workers.
            </p>
          </div>

          <div className="cluster-last-checked">
            <Clock3 size={14} />
            Last UI refresh: {lastChecked}
          </div>
        </div>

        {/* Toolbar */}
        <div className="cluster-toolbar">

          <div className="cluster-search">
            <Search size={17} />

            <input
              type="text"
              placeholder="Search node name, ID or IP address..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </div>

          <div className="cluster-filter">
            <Filter size={15} />

            <select
              value={filter}
              onChange={(event) => setFilter(event.target.value)}
            >
              <option value="All">All Nodes</option>
              <option value="Healthy">Healthy</option>
              <option value="Warning">Warning</option>
              <option value="Offline">Offline</option>
            </select>
          </div>
        </div>

        {/* Table */}
        <div className="cluster-table-wrapper">
          <table className="cluster-table">
            <thead>
              <tr>
                <th>NODE DETAILS</th>
                <th>STATUS</th>
                <th>CPU USAGE</th>
                <th>MEMORY</th>
                <th>LATENCY</th>
                <th>REQUESTS</th>
                <th>ACTION</th>
              </tr>
            </thead>

            <tbody>
              {filteredNodes.map((node) => (
                <tr key={node.id}>
                  <td>
                    <div className="cluster-node-details">
                      <div className="cluster-node-avatar">
                        <Server size={17} />
                      </div>

                      <div>
                        <strong>{node.name}</strong>
                        <span>{node.id}</span>
                      </div>
                    </div>
                  </td>

                  <td>
                    <StatusBadge status={node.status} />
                  </td>

                  <td>
                    <UsageBar value={node.cpu} type="" />
                  </td>

                  <td>
                    <UsageBar value={node.memory} type="" />
                  </td>

                  <td>
                    <span className="cluster-latency">
                      {node.latency ? `${node.latency} ms` : "--"}
                    </span>
                  </td>

                  <td>
                    {node.requests.toLocaleString("en-IN")}
                  </td>

                  <td>
                    <button
                      className="cluster-action-button"
                      type="button"
                      title="View node details"
                      onClick={() => setSelectedNode(node)}
                    >
                      <MoreHorizontal size={19} />
                    </button>
                  </td>
                </tr>
              ))}

              {filteredNodes.length === 0 && (
                <tr>
                  <td colSpan="7" className="cluster-empty">
                    No nodes found matching your search.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="cluster-table-footer">
          <span>
            Showing {filteredNodes.length} of {nodes.length} nodes
          </span>

          <span>
            <Layers size={14} />
            Distributed Memory Grid
          </span>
        </div>
      </div>

      {/* Node Details Modal */}
      {selectedNode && (
        <div
          className="cluster-modal-overlay"
          onClick={() => setSelectedNode(null)}
        >
          <div
            className="cluster-modal"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="cluster-modal-header">
              <div>
                <span>NODE INFORMATION</span>
                <h2>{selectedNode.name}</h2>
              </div>

              <button
                type="button"
                onClick={() => setSelectedNode(null)}
                aria-label="Close node details"
              >
                ×
              </button>
            </div>

            <div className="cluster-modal-body">
              <div className="cluster-modal-status">
                <StatusBadge status={selectedNode.status} />
                <span>{selectedNode.id}</span>
              </div>

              <div className="cluster-detail-grid">
                <div>
                  <span>IP Address</span>
                  <strong>{selectedNode.host}</strong>
                </div>

                <div>
                  <span>Region</span>
                  <strong>{selectedNode.region}</strong>
                </div>

                <div>
                  <span>Node Role</span>
                  <strong>{selectedNode.role}</strong>
                </div>

                <div>
                  <span>Uptime</span>
                  <strong>{selectedNode.uptime}</strong>
                </div>

                <div>
                  <span>CPU Usage</span>
                  <strong>{selectedNode.cpu}%</strong>
                </div>

                <div>
                  <span>Memory Usage</span>
                  <strong>{selectedNode.memory}%</strong>
                </div>

                <div>
                  <span>Storage Usage</span>
                  <strong>{selectedNode.storage}%</strong>
                </div>

                <div>
                  <span>Inference Latency</span>
                  <strong>
                    {selectedNode.latency
                      ? `${selectedNode.latency} ms`
                      : "--"}
                  </strong>
                </div>

                <div>
                  <span>Processed Requests</span>
                  <strong>{selectedNode.requests.toLocaleString("en-IN")}</strong>
                </div>
              </div>
            </div>

            <div className="cluster-modal-footer">
              <button
                type="button"
                onClick={() => setSelectedNode(null)}
              >
                Close Details
              </button>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}

export default Cluster;
