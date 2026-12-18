# Inside the UniFi Dream Router power supply

## 00:00 · Where do the 54 volts come from?

Look at the markings on these two connectors. 22 V, and right next to it, 54.

Now look inside the transformer. Its power secondary has just four turns of wire.

One winding. Two output voltages. Where does the higher one come from?

This is the power supply inside the UniFi Dream Router. It fits in the palm of your hand.

Two ports on the router can deliver power to other devices over the Ethernet cable.

Picture a camera turning on its infrared lights at night. Suddenly it needs more power.

Which of those two voltages will dip? Hold on to your guess until the load test.

First we'll build the board piece by piece, then follow a pulse of energy all the way to the output.

This is a virtual teardown. Mains voltage is dangerous. Capacitors can hold a charge even with the plug out.

Keep away from the terminals and leave the board unpowered. We'll work with pictures and simulations.

## 01:02 · Rebuilding a board from pictures

Watch the rim of this capacitor as the camera moves. It seems to slide across the board.

The taller the part, the farther its top appears to move. That's parallax.

We combined eight photographs with 59 video frames. The mounting holes gave us common landmarks.

Triangulating those views gave us a model of the front with over a million colored points.

See the holes in the shiny metal? A reflection moves with the camera and fools the software.

For scale, we assumed the board was 100 by 75 mm.

That puts the top of this block at 14.3 mm. That's lower than in our first drawing.

Flip the board over. The solder joints on the back show where the leads come through the laminate.

Line up two photos using those same holes. A trace lost in the glare comes back into view.

Here, though, resin covers three leads. Changing the angle won't reveal what's underneath.

Keep an eye on the labels from here on. They separate photographic evidence from our working theories.

## 02:08 · Beneath the components

Let's build this board from the ground up, starting with an insulating sheet.

On the surfaces, copper forms narrow traces and broad areas that distribute current.

The green coating is the solder mask. It leaves the metal exposed at the pads.

Here's a cross section of a tiny via. Its plated wall can connect the two sides.

Surface mount resistors, diodes and integrated circuits sit directly on the pads.

In a typical assembly line, a stencil prints solder paste. A machine places the components.

In a reflow oven, the alloy melts and wets the contacts. As it cools, the joint solidifies.

The transformer pins go right through the board. On the back, solder wraps around each pin.

Notice the beads of adhesive beside the taller parts. They help keep those parts from moving.

This footprint has eight empty pads. We still don't know what U9 would have done.

We counted 106 fitted components. The actual factory sequence remains unknown.

## 03:13 · Noise at the input

Let's follow the power. The router accepts 100 to 240 V AC.

One trace passes through this fuse. Under the microscope there's a T before the two amp rating.

The T means time delay. Charging the capacitors at startup draws a brief surge of current.

The yellow disk does a different job. Its partial marking points to a varistor.

It sits across the lines. During a voltage surge it conducts more current, helping to limit the peak.

Trace both paths to these two coils. They share a single magnetic core.

With current going out on one wire and back on the other, the magnetic fluxes tend to cancel.

Now add a noise current flowing the same way on both wires. The fluxes add up.

The coils present a higher impedance to that noise. That's how a common mode choke works.

What about noise between the two wires? That's where these two gray blocks come in.

They're X2 capacitors. The larger one reads 0.33 µF. The smaller one reads 0.1.

At high frequencies they give the noise current a low impedance path from one line to the other.

Two resistors in series help discharge the input filter. The large capacitors sit beyond the bridge.

## 04:34 · AC to the DC bus

Wedged between the choke and the capacitors is a black package with four leads.

Two traces feed the middle pins. The outer ones lead to the bus. That fits a bridge rectifier.

Let's open up that bridge in the diagram. On this half cycle, current flows through two diodes.

Reverse the input voltage and the other pair takes over. Watch the arrow through the load.

Current still flows the same way through the load. At 60 Hz, we get 120 peaks per second.

How high are those peaks? The 127 V at the outlet are the effective value of the sine wave.

Multiply by the square root of two. The ideal peak is nearly 180 V.

The larger capacitor reads 68 µF. The owner reports 33 for the smaller one.

In the parallel connection we've drawn here, that adds up to 101 µF.

When the bridge can supply more voltage than the capacitors hold, a pulse of current tops them up.

Between pulses the load draws on that reserve. That's why the line slopes down here.

In a 30 W simulation, the extra capacitance cuts the ripple from 18 to about 12 V.

At 177 V that reserve is nearly 1.6 J. Stored energy scales with voltage squared.

## 06:00 · The flyback switch

We now have a high DC voltage. How do we get 22 V on the other side?

A constant voltage across the primary would drive current up until the core saturates or protection kicks in.

The clue is this metal tab beside the yellow tape. Take a look through the microscope.

The last characters and the shape of the tab suggest a 700 V MOSFET.

The gate controls an electronic switch. Enough voltage from gate to source opens a conducting channel.

Startup is one of the gaps in our drawing. A diode and a resistor may help power the controller.

This 0.47 Ω resistor could turn the switch current into a voltage signal.

Close the switch in our model. The primary current ramps up. Energy builds in the magnetic field.

Meanwhile, the secondary polarity blocks the diode. The output capacitor supplies the load.

Open the switch. The polarity reverses. Now current flows through the diode and recharges the capacitor.

Here the secondary current falls to zero before the next pulse. That's discontinuous conduction.

Starting from zero, doubling the peak current stores four times the energy at the same inductance.

That's the flyback cycle. We chose 65 kHz for the model. The actual switching frequency is unknown.

## 07:25 · Winding the transformer

Back to the yellow tape. Two lines give us a lead. ATQ27. 455.

A Semitel drawing shows that part number, the same pin layout and three wires leaving the body.

Let's pull the tape and the two core halves apart. We've color coded the layers in this reconstruction.

In the center sits the bobbin. It shapes the coils and keeps the wire in place.

The first winding makes sixteen turns. Two parallel strands go around together on every turn.

Each strand is 0.4 mm across. The pair still counts as one turn per revolution.

Insulation goes over that. Then the secondary takes just four turns of heavier wire.

Now the primary makes a comeback. Fifteen more turns are wired in series with the first sixteen.

The joint is on pin four. That pin is cut short. It explains what looks like a missing solder joint.

The secondary ends up between two sections of the primary. That arrangement improves magnetic coupling.

Divide 31 by four. The turns ratio comes to 7.75 to one.

That ratio relates induced voltages at the same instant. Predicting the output also takes timing.

There are three more turns in an auxiliary winding. They help power the primary controller.

With a diode and a small capacitor, that simulated circuit supplies about 16.5 V.

What about the 100 kHz on the data sheet? That's the frequency used to measure inductance.

## 09:03 · Why the black wire swings

Count the leads coming off the top of the transformer. One white, one black. What's this one underneath?

The owner confirmed all three solder points. The yellow one sits by the primary return.

The drawing shows a 6 mm strip of copper foil with a single lead near pin five.

The foil can divert noise currents between windings. A shield like that would explain the yellow lead.

Notice the gap in the foil. Closing that loop would create a shorted turn.

That leaves the white and black ends of the four turns. In our drawing the white wire goes to positive.

And the black wire? The trace leads to the tab of D6. The rectifier appears to sit in the return path.

These dots mark the winding ends that rise together. Take the secondary return as zero volts.

When the switch closes, the black lead rises to nearly 43 V in our 127 V simulation.

When the switch opens, the black wire drops just below zero. Now the diode conducts.

Follow the current through the diode, up the black wire and through the four turns to the white lead.

Here, the black wire changes voltage every cycle. Color alone can't tell us what a wire does.

## 10:22 · The hidden voltage spike

Some of the magnetic flux from the primary misses the turns of the secondary.

We represent that effect with a leakage inductance. It stores energy too.

The instant the switch opens, that trapped energy can drive a voltage spike on the drain.

Look at this cluster on the back. A diode, a capacitor and two resistors suggest a voltage clamp.

The diode conducts during the spike. The capacitor takes charge. The resistors dissipate energy as heat.

Across five samples in the test report, leakage averaged 3.34 µH.

The specified limit is 25. Let's compare both values with the same 127 V input.

With a simple switch model the drain peak jumps from 436 to 656 V.

Power lost in the two resistors together goes from half a watt to about 1.7 W.

Model the capacitance as a function of voltage and the second peak approaches 695 V.

It's tempting to call the difference a safety margin. We still lack the exact part and the real waveform.

## 11:36 · When a marking misleads

On the other side of the board, D6 sets a trap. You can clearly read 10T100.

We found the same code in a catalog. But the leads on that part are much farther apart.

Across six photos, the spacing between the small joints is close to 1.9 mm.

That points to a different package family. The actual voltage rating is still unknown.

Beside it, D11 is marked DX. It might suppress spikes. How could we test that idea?

First we left that branch out of the simulation and set the input to 230 V.

With time steps up to 40 ns, the black wire peaked at about 90 V in this run.

With a smaller step and tighter tolerance, the peak climbed past 114 V.

The difference is hidden in a tiny slice of time. A coarse calculation can miss the tip of a pulse.

Now include a hypothetical 100 V suppressor. The peak drops to about 108 V.

Changing the model changes the story at the diode. Yet the output stays close to 22 V.

## 12:47 · Regulating 22 volts with light

How does the primary know when to back off? Look at this strip of bare board.

It separates the mains side from the output side. Each side has its own zero volt reference.

This blue disk appears to couple the two sides capacitively. We can't read its safety class.

The control signal can cross that gap as light. Take a closer look at U8.

Inside an optocoupler, a light emitting diode shines on a transistor. More light changes its current.

What controls the light? Two resistors tap off a small fraction of the output voltage.

The marking on U7 fits an adjustable reference of about 2.5 V.

As the output rises, our model drives more current through the LED. The controller cuts energy in later pulses.

When the load pulls the voltage down, the opposite happens. That's negative feedback.

But where does the sample come from? Before or after this small inductor, L7?

With different dividers, both versions give nearly 22 V. Watch how the ripple at the reference changes.

The average alone would hide that difference. We still need to find where this trace goes.

## 14:02 · A second converter

Back to our opening puzzle. The 22 V rail reaches a fork in the road.

One branch passes through the output filter and heads to the angled connector.

The other leads to this integrated circuit. Flip the board and read the marking.

LM5121. The data sheet identifies it as a synchronous boost controller.

There's our second stage. It explains the 54 V, which fit the range for power over Ethernet.

The supply provides power. Detecting a device that supports PoE is a job for the port electronics.

On the front, three MOSFETs surround this gray block. Only two share the same marking.

The odd one out has a likely role. It can disconnect the input to the boost stage.

Turn one over in the model. The drain pad extends under the package.

Now watch the pair. The lower switch turns on. Current builds up in the inductor.

During that interval, the output capacitors supply the entire load on the 54 V rail.

When the lower switch opens, current has to keep flowing. The node rises and the upper switch conducts.

The inductor voltage adds to the input. That's how a single four turn winding can feed both branches.

## 15:22 · Four microseconds

There's a brief moment when both switches are off. It's called dead time.

If both were on at once, they'd create a low resistance path across the output.

How do you drive the upper switch as its source moves? With a small floating capacitor.

It charges while the node is low, then rides up with it, keeping the gate drive above the source.

What share of the cycle goes to the lower switch? Assume continuous current and zero losses.

As current rises, the inductor sees 22 V. As it falls, the voltage reverses to minus 32.

For the current to finish where it started, those two shaded areas have to balance.

It works out to one minus 22 divided by 54. About 59% of each cycle.

At the 250 kHz we chose for this test, each cycle lasts four microseconds.

We've interpreted the code 121 as 120 µH. That's an assumption.

Multiply the inductor voltage by the time current rises, then divide by the inductance.

The predicted ripple is 0.435 A. The simulation gives 0.443.

## 16:38 · Current and power

How does the controller see that current? Through these two resistors with identical markings.

Each one is 60 mΩ. In parallel, their combined resistance is cut in half.

Two fine traces carry the voltage difference to the controller's current sense inputs.

For example, one amp through 30 mΩ produces 30 mV.

The typical threshold on the data sheet is 75 mV. That works out to two and a half amps.

Watch what that number means. It estimates peak inductor current. Average output current is much lower.

Suppose the load draws half an amp at 54 V. That's 27 W at the output.

Even with perfect efficiency, the 22 V branch has to supply more than an amp to do that.

Before the connector there's another filter. The inductors and capacitors smooth out the ripple.

These figures describe a conversion example. Each Ethernet port has its own power limit.

## 17:42 · Which output will dip?

Remember the camera switching on its lights? Let's recreate a rise in load on the computer.

We'll use resistors to stand in for the combined load. The capacitors start out charged.

We start with 44 Ω on the first rail and 180 on the second.

At one and a half milliseconds, another resistor switches in. The parallel combination drops to 108 Ω.

At 54 V the requested current jumps from 0.3 to half an amp.

Watch the dip. Before the controller can respond, the capacitors have to make up the difference.

The voltage bottoms out at 52.85 V. Now look at the other trace.

Both dip. The boost converter draws more current from the very same 22 V rail.

Both controllers respond. Over the last two milliseconds, the averages settle close to their targets.

We ran the calculation in two simulators. Their minimum voltages differ by less than a millivolt.

With the manufacturer's model and a fixed input, the minimum is close too. The recovery changes.

In that last model, starting with an empty output capacitor sends the voltage past 62 V.

That result depends on the starting conditions. We still need measurements of the actual board.

## 19:06 · The answer in one pulse

Let's put the supply back together and follow one last pulse. Start at the wall outlet.

The filter reduces noise. The bridge rectifies the AC. The capacitors hold up the DC bus.

The switch builds a magnetic field in the transformer. When it opens, energy reaches the four turns.

The diode completes the return path. Light carries feedback in the opposite direction.

One winding supplies both branches. The boost converter creates the second voltage.

There are still 13 unassigned terminals in our drawing, including three on the primary controller.

If you recognize the chip at U4, which document could settle the pinout question?

The photos, waveforms and model are linked below. Now it's your turn to explore the board.
