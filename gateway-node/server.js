const express = require("express");
const axios = require("axios");
const cors = require("cors");

const app = express();

app.use(cors());
app.use(express.json());

const PYTHON_BACKEND = "http://127.0.0.1:8001";


app.get("/", (req, res) => {
    res.send("Node Gateway Running");
});


app.post("/ask", async (req, res) => {
    try {
        const response = await axios.post(`${PYTHON_BACKEND}/ask`, {
            query: req.body.query
        });

        res.json({
            status: "success",
            source: "node-gateway",
            data: response.data
        });

    } catch (error) {
        res.status(500).json({
            status: "error",
            message: error.message
        });
    }
});


app.listen(3001, () => {
    console.log("Gateway running on port 3001");
});