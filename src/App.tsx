import { useEffect, useState } from 'react';
import * as he from 'he';
import './App.css';

function App() {
  const [terms, setTerms] = useState<{ [term: string]: string }>({});
  const [term, setTerm] = useState("202605");
  const [description, setDescription] = useState("");
  const [classes, setClasses] = useState<any[]>([]);

  const parseDaysOfWeek: (_: any) => string = (data: any) => {
    return [["sunday", "U"], ["monday", "M"], ["tuesday", "T"], ["wednesday", "W"], ["thursday", "R"], ["friday", "F"], ["saturday", "S"]].map(([day, c]) =>
      data[day] ? c : " "
    ).join("");
  };

  useEffect(() => {
    (async () => {
      const terms = await (await fetch("terms.json", {
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        }
      })).json();
      setTerms(terms);
    })()
  }, []);

  useEffect(() => {
    (async () => {
      const data = await (await fetch(`classes-${term}.json`, {
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        }
      })).json();
      let { description, classes } = data;
      classes.sort((a: any, b: any) => {
        if (a["subject"] < b["subject"]) {
          return -1;
        }
        if (a["subject"] > b["subject"]) {
          return 1;
        }

        if (+a["courseNumber"] < +b["courseNumber"]) {
          return -1;
        }
        if (+a["courseNumber"] > +b["courseNumber"]) {
          return 1;
        }

        return 0;
      });
      setDescription(description);
      setClasses(classes);
    })()
  }, [term]);

  return (
    <div className="App">
      <select value={term} onChange={e => setTerm(e.target.value)}>
        {Object.entries(terms).map(([id, desc]: [string, string]) => <option value={id} key={id}>{desc}</option>)}
      </select> Term <br />
      <table>
        <thead>
          <tr>
            <th>Subject</th>
            <th>Course ID</th>
            <th>Course Title</th>
            <th>Credit</th>
            <th>CRN</th>
            <th>Section</th>
            <th>Instructor</th>
            <th>Building</th>
            <th>Room</th>
            <th>Days</th>
            <th>Begin</th>
            <th>End</th>
            <th>Start Date</th>
            <th>End Date</th>
            <th>Capacity</th>
          </tr>
        </thead>
        <tbody>
          {
            classes.map((class_data, idx) => {
              return (<tr>
                <td>{class_data["subject"]}</td>
                <td>{class_data["courseNumber"]}</td>
                <td>{he.decode(class_data["courseTitle"])}</td>
                <td>{class_data["creditHours"]}</td>
                <td>{class_data["courseReferenceNumber"]}</td>
                <td>{class_data["sequenceNumber"]}</td>
                <td>{class_data["faculty"].map((f: any) => f["displayName"]).join(", ")}</td>
                <td>{class_data["meetingsFaculty"].map((m: any) => <>{m["meetingTime"]["building"]}<br /></>)}</td>
                <td>{class_data["meetingsFaculty"].map((m: any) => <>{m["meetingTime"]["room"]}<br /></>)}</td>
                <td>{
                  class_data["meetingsFaculty"].map((m: any) => <>{parseDaysOfWeek(m["meetingTime"])}<br /></>) // TODO: fix
                }</td>
                <td>{class_data["meetingsFaculty"].map((m: any) => <>{m["meetingTime"]["beginTime"]}<br /></>)}</td>
                <td>{class_data["meetingsFaculty"].map((m: any) => <>{m["meetingTime"]["endTime"]}<br /></>)}</td>
                <td>{class_data["meetingsFaculty"].map((m: any) => <>{m["meetingTime"]["startDate"]}<br /></>)}</td>
                <td>{class_data["meetingsFaculty"].map((m: any) => <>{m["meetingTime"]["endDate"]}<br /></>)}</td>
                <td>{class_data["maximumEnrollment"]}</td>
              </tr>)
            })
          }
        </tbody>
      </table>
      <code>{JSON.stringify(classes[45], null, 1)}</code>
    </div>
  );
}

export default App;
